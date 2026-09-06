# Account Security and Authentication Guide

## Two-Factor Authentication (2FA)
CloudScale enforces Two-Factor Authentication (2FA) for all workspace administrators. 
- Supported 2FA methods include Authenticator Apps (Google Authenticator, Authy, 1Password) and FIDO2/WebAuthn Hardware Security Keys (YubiKey).
- SMS 2FA is supported for legacy accounts but is deprecated for security reasons.

### Resetting 2FA Access
If an administrator loses access to their 2FA device:
1. Use one of the 10 emergency backup recovery codes generated during initial 2FA setup.
2. If backup codes are unavailable, an account owner must contact security-support@cloudscale.io and provide verification of identity via ID document upload.

## Password Requirements
Passwords must be at least 12 characters long and contain at least one uppercase letter, one lowercase letter, one numeric digit, and one special character (!@#$%^&*). Passwords automatically expire every 180 days for enterprise workspaces.

## API Key Security
API keys provide full programmatic access to your workspace resources.
- Always store API keys in environment variables or secret managers (HashiCorp Vault, AWS Secrets Manager).
- Never commit API keys to public source repositories. If an API key is leaked, immediately revoke it via **Settings > Security > API Keys** in the CloudScale dashboard.
