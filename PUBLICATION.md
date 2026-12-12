# Public content policy

This repository is public by design. Every committed file and its history may be read, copied or indexed by anyone.

## Allowed content

- Public organization presentation.
- Reviewed descriptions of project components, current limitations and public resources.
- Links to the official website and preview.
- A small read-only verification workflow and its source.

## Not permitted

- Operating system source, internal engineering documentation, unpublished release notes or internal logs.
- Installation images, executables, development packages or artifact links.
- Credentials, personal information or private service endpoints.
- Unreviewed exports from another repository.

Maintain the public profile manually using reviewed public text. Never mirror another repository, copy its history or add an automated credential-bearing cross-repository publisher. Keep public and private repositories separate.

The verification workflow checks a fixed file allowlist, approved links, common credential patterns and the public visibility flag. It detects some mistakes after a push; it does not prevent all disclosures and is not a comprehensive security audit. An authorized maintainer must review changes before publishing. Do not rely on a filename or ignored directory to enforce access restrictions.

If sensitive information is published accidentally, notify the project owners, revoke exposed credentials, restrict further access as appropriate, and assess existing copies and history. Removing the latest file alone cannot undo a public disclosure.

[Official information and security guidance](https://projectcendery.top/security)
