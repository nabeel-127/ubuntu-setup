from __future__ import annotations

import base64
import binascii
import hashlib
import json
import re
import ssl
import subprocess
import tempfile
import textwrap
import time
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from system.paths import CERTIFICATES_DIR

if TYPE_CHECKING:
    from runtime.runner import RuntimeContext


CATO_CERT_NAME = "CatoNetworksRootCA.crt"
CATO_CERT_PATH = CERTIFICATES_DIR / CATO_CERT_NAME
CATO_ROOT_COMMON_NAME = "Cato Networks Root CA"
CATO_ROOT_ORGANIZATION = "Cato Networks Ltd."
CATO_ROOT_FINGERPRINT = "03:CB:01:60:35:6C:41:5A:E3:7F:B5:75:7C:4F:C6:2A:C1:E0:79:AC:16:28:94:41:5B:FA:A8:B2:7E:BF:D2:B1"
SYSTEM_CERT_DIR = Path("/usr/local/share/ca-certificates/ubuntu-setup")

_PEM_CERT_RE = re.compile(
    r"-----BEGIN CERTIFICATE-----\s*(?P<body>[A-Za-z0-9+/=\s]+?)\s*-----END CERTIFICATE-----",
    re.DOTALL,
)


@dataclass(frozen=True)
class TrustedCertificate:
    name: str
    pem: str
    fingerprint: str
    source: str


class BundledCertificateInvalid(RuntimeError):
    pass


def configure_trusted_certificates(context: RuntimeContext) -> None:
    certificates = _certificates_for_context(context)
    if not certificates:
        return

    if context.command.dry_run:
        for certificate in certificates:
            destination = SYSTEM_CERT_DIR / _safe_certificate_filename(certificate.name)
            print(f"[DRY-RUN] install trusted CA {certificate.name} from {certificate.source} to {destination}")
        print("[DRY-RUN] sudo update-ca-certificates")
        return

    context.command.ensure_sudo()
    changed = False
    for certificate in certificates:
        destination = SYSTEM_CERT_DIR / _safe_certificate_filename(certificate.name)
        if _installed_certificate_matches(destination, certificate.pem):
            context.command.info(f"Trusted CA already installed: {certificate.name}")
            continue
        context.command.info(f"Installing trusted CA: {certificate.name}")
        context.command.root_write_text(destination, certificate.pem)
        changed = True

    if changed:
        context.command.run(["update-ca-certificates"], sudo=True)


def _certificates_for_context(context: RuntimeContext) -> list[TrustedCertificate]:
    certificates: list[TrustedCertificate] = []

    if not context.skip_bundled_ca:
        bundled_error: BundledCertificateInvalid | None = None
        try:
            bundled = _bundled_cato_certificate()
        except BundledCertificateInvalid as exc:
            bundled = None
            bundled_error = exc

        host = _windows_host_cato_certificate(context)
        if bundled is not None:
            certificates.append(bundled)
        if host is not None:
            certificates.append(host)
        elif bundled is None and bundled_error is not None:
            raise RuntimeError(
                "Bundled Cato root certificate failed validation, and no valid Cato root "
                "certificate was found in the Windows host trust store."
            ) from bundled_error

    for path in context.extra_ca_certs:
        certificates.append(_extra_certificate(path))

    return _deduplicate_certificates(certificates)


def _bundled_cato_certificate() -> TrustedCertificate | None:
    if not CATO_CERT_PATH.exists():
        return None

    try:
        pem, fingerprint = _read_certificate(CATO_CERT_PATH)
    except RuntimeError as exc:
        raise BundledCertificateInvalid(str(exc)) from exc
    if fingerprint != CATO_ROOT_FINGERPRINT:
        raise BundledCertificateInvalid(f"Unexpected bundled Cato root fingerprint: {fingerprint}")
    try:
        _validate_cato_certificate(pem, fingerprint)
    except RuntimeError as exc:
        raise BundledCertificateInvalid(str(exc)) from exc
    return TrustedCertificate(
        name=CATO_CERT_NAME,
        pem=pem,
        fingerprint=fingerprint,
        source="bundled certificate",
    )


def _windows_host_cato_certificate(context: RuntimeContext) -> TrustedCertificate | None:
    if not context.host.is_wsl or not context.command.command_exists("powershell.exe"):
        return None
    if context.command.dry_run:
        context.command.info("WSL detected; would inspect Windows trusted root certificates for Cato root CA.")
        return None

    script = r"""
$ErrorActionPreference = 'Stop'
$stores = @('Cert:\LocalMachine\Root', 'Cert:\CurrentUser\Root')
$certs = Get-ChildItem -Path $stores |
  Where-Object {
    $_.Subject -like '*CN=Cato Networks Root CA*' -and
    $_.Subject -like '*O=Cato Networks Ltd.*' -and
    $_.Issuer -eq $_.Subject -and
    $_.NotAfter -gt (Get-Date) -and
    ($_.Extensions | Where-Object { $_.Oid.Value -eq '2.5.29.19' } | ForEach-Object { $_.Format($false) }) -match 'Subject Type=CA'
  } |
  ForEach-Object {
    $sha256 = [System.BitConverter]::ToString([System.Security.Cryptography.SHA256]::Create().ComputeHash($_.RawData))
    $body = [Convert]::ToBase64String($_.RawData, 'InsertLineBreaks')
    [PSCustomObject]@{
      Subject = $_.Subject
      Issuer = $_.Issuer
      NotAfter = $_.NotAfter.ToString('o')
      FingerprintSHA256 = $sha256
      Pem = "-----BEGIN CERTIFICATE-----`n$body`n-----END CERTIFICATE-----`n"
    }
  } |
  Sort-Object FingerprintSHA256 -Unique
$certs | ConvertTo-Json -Depth 4
"""
    result = context.command.run(
        ["powershell.exe", "-NoProfile", "-Command", script],
        capture=True,
        check=False,
    )
    if result.returncode != 0:
        context.command.warn("Could not inspect Windows trusted root certificates from WSL.")
        return None

    candidates = _parse_windows_certificate_json(result.stdout)
    if not candidates:
        return None
    if len(candidates) > 1:
        fingerprints = ", ".join(candidate.fingerprint for candidate in candidates)
        raise RuntimeError(f"Multiple Cato root certificates found in Windows trust store: {fingerprints}")
    return candidates[0]


def _parse_windows_certificate_json(output: str) -> list[TrustedCertificate]:
    output = output.strip()
    if not output:
        return []
    try:
        data = json.loads(output)
    except json.JSONDecodeError as exc:
        raise RuntimeError("Could not parse Windows Cato certificate export") from exc

    if isinstance(data, dict):
        rows = [data]
    elif isinstance(data, list):
        rows = [row for row in data if isinstance(row, dict)]
    else:
        return []

    certificates: list[TrustedCertificate] = []
    for row in rows:
        pem = str(row.get("Pem", ""))
        try:
            normalized_pem, fingerprint = _certificate_from_text(pem)
            _validate_cato_certificate(normalized_pem, fingerprint)
        except RuntimeError:
            continue
        certificates.append(
            TrustedCertificate(
                name=CATO_CERT_NAME,
                pem=normalized_pem,
                fingerprint=fingerprint,
                source="Windows host trust store",
            )
        )
    return certificates


def _extra_certificate(path: Path) -> TrustedCertificate:
    pem, fingerprint = _read_certificate(path)
    info = _decode_certificate(pem)
    _require_not_expired(info, path.name)
    return TrustedCertificate(
        name=path.name,
        pem=pem,
        fingerprint=fingerprint,
        source=str(path),
    )


def _validate_cato_certificate(pem: str, fingerprint: str) -> None:
    info = _decode_certificate(pem)
    _require_not_expired(info, CATO_CERT_NAME)
    subject = _name_parts(info.get("subject", ()))
    issuer = _name_parts(info.get("issuer", ()))
    if subject != issuer:
        raise RuntimeError("Cato root certificate is not self-issued")
    if subject.get("commonName") != CATO_ROOT_COMMON_NAME or subject.get("organizationName") != CATO_ROOT_ORGANIZATION:
        raise RuntimeError("Cato root certificate subject does not match the expected issuer")
    if fingerprint == _colon_fingerprint(_der_from_pem(pem)):
        return
    raise RuntimeError("Cato root certificate fingerprint could not be verified")


def _require_not_expired(info: dict, name: str) -> None:
    not_after = info.get("notAfter")
    if not not_after:
        raise RuntimeError(f"{name} has no notAfter value")
    if ssl.cert_time_to_seconds(str(not_after)) <= time.time():
        raise RuntimeError(f"{name} is expired")


def _read_certificate(path: Path) -> tuple[str, str]:
    try:
        data = path.read_bytes()
    except OSError as exc:
        raise RuntimeError(f"Could not read certificate: {path}") from exc
    return _certificate_from_bytes(data)


def _certificate_from_text(text: str) -> tuple[str, str]:
    return _certificate_from_bytes(text.encode("utf-8"))


def _certificate_from_bytes(data: bytes) -> tuple[str, str]:
    text = data.decode("utf-8", errors="ignore")
    match = _PEM_CERT_RE.search(text)
    if match:
        try:
            der = base64.b64decode("".join(match.group("body").split()), validate=True)
        except binascii.Error as exc:
            raise RuntimeError("Invalid PEM certificate data") from exc
    else:
        der = data
    pem = _pem_from_der(der)
    return pem, _colon_fingerprint(der)


def _der_from_pem(pem: str) -> bytes:
    match = _PEM_CERT_RE.search(pem)
    if not match:
        raise RuntimeError("Invalid PEM certificate data")
    try:
        return base64.b64decode("".join(match.group("body").split()), validate=True)
    except binascii.Error as exc:
        raise RuntimeError("Invalid PEM certificate data") from exc


def _pem_from_der(der: bytes) -> str:
    encoded = base64.b64encode(der).decode("ascii")
    body = "\n".join(textwrap.wrap(encoded, 64))
    return f"-----BEGIN CERTIFICATE-----\n{body}\n-----END CERTIFICATE-----\n"


def _colon_fingerprint(der: bytes) -> str:
    digest = hashlib.sha256(der).hexdigest().upper()
    return ":".join(digest[index : index + 2] for index in range(0, len(digest), 2))


def _decode_certificate(pem: str) -> dict:
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".crt", delete=False) as handle:
        handle.write(pem)
        temp_path = Path(handle.name)
    try:
        return ssl._ssl._test_decode_cert(str(temp_path))  # type: ignore[attr-defined]
    except Exception as exc:
        raise RuntimeError("Could not parse certificate") from exc
    finally:
        temp_path.unlink(missing_ok=True)


def _name_parts(rows: object) -> dict[str, str]:
    parts: dict[str, str] = {}
    if not isinstance(rows, tuple):
        return parts
    for row in rows:
        if not isinstance(row, tuple):
            continue
        for pair in row:
            if isinstance(pair, tuple) and len(pair) == 2:
                parts[str(pair[0])] = str(pair[1])
    return parts


def _installed_certificate_matches(destination: Path, pem: str) -> bool:
    try:
        return destination.read_text(encoding="utf-8") == pem
    except OSError:
        return False


def _safe_certificate_filename(name: str) -> str:
    stem = re.sub(r"[^A-Za-z0-9_.-]+", "-", Path(name).name).strip(".-")
    if not stem:
        stem = "extra-ca"
    if not stem.endswith(".crt"):
        stem = f"{stem}.crt"
    return stem


def _deduplicate_certificates(certificates: list[TrustedCertificate]) -> list[TrustedCertificate]:
    unique: list[TrustedCertificate] = []
    seen: set[str] = set()
    for certificate in certificates:
        if certificate.fingerprint in seen:
            continue
        seen.add(certificate.fingerprint)
        unique.append(certificate)
    return unique
