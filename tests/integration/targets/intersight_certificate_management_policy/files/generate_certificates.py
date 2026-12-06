#!/usr/bin/env python
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

import base64
import datetime
import json

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID


def generate_certificate(common_name, is_ca):
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, common_name)])
    now = datetime.datetime.now(datetime.timezone.utc)
    certificate = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(private_key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - datetime.timedelta(days=1))
        .not_valid_after(now + datetime.timedelta(days=365))
        .add_extension(x509.BasicConstraints(ca=is_ca, path_length=None), critical=True)
        .add_extension(x509.SubjectKeyIdentifier.from_public_key(private_key.public_key()), critical=False)
        .sign(private_key, hashes.SHA256())
    )
    return (
        base64.b64encode(certificate.public_bytes(serialization.Encoding.PEM)).decode('ascii'),
        base64.b64encode(private_key.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        )).decode('ascii'),
    )


def main():
    rootca_certificate = generate_certificate('test-rootca.example.com', is_ca=True)[0]
    imc_certificate, imc_private_key = generate_certificate('test-imc.example.com', is_ca=False)
    print(json.dumps({
        'rootca_certificate': rootca_certificate,
        'imc_certificate': imc_certificate,
        'imc_private_key': imc_private_key,
    }))


if __name__ == '__main__':
    main()
