# Troubleshooting Common Errors

## Error 401 Unauthorized
**Cause**: Missing or invalid API key in the `Authorization` header, or the key has been revoked.
**Resolution**: Check that your API key is correctly formatted as `Bearer cs_live_...` and is active in **Settings > API Keys**.

## Error 403 Forbidden
**Cause**: The API key lacks sufficient RBAC (Role-Based Access Control) permissions for the requested resource, or IP whitelisting is enabled.
**Resolution**: Check your workspace permissions under **Settings > Team Roles**, or verify your server IP is listed in **Settings > IP Allowlist**.

## Error 429 Rate Limit Exceeded
**Cause**: Your application sent too many requests in a short time frame.
**Resolution**: Implement exponential backoff in your code and honor the `Retry-After` response header. Upgrade to Pro or Enterprise for higher rate limits.

## Webhook Delivery Failures
**Cause**: Your server timed out (>5000ms response time) or responded with an HTTP status code outside the 200-299 range.
**Resolution**: Ensure your webhook handler returns `HTTP 200 OK` asynchronously before performing heavy long-running tasks.
