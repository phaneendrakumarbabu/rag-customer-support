# Integrations & Webhooks

## Available Integrations

CloudScale integrates natively with the following services:

| Category | Services |
|----------|----------|
| Source Control | GitHub, GitLab, Bitbucket |
| Project Management | Jira, Linear, Asana, Trello |
| Communication | Slack, Microsoft Teams, Discord |
| CI/CD | GitHub Actions, CircleCI, Jenkins |
| Observability | Datadog, PagerDuty, Grafana |
| Cloud Providers | AWS, GCP, Azure |

## Setting Up an Integration
1. Go to **Settings > Integrations**.
2. Click **Connect** next to the desired service.
3. You will be redirected to the OAuth authorization page.
4. Grant the requested permissions and return to CloudScale.
5. The integration status changes to **Connected** within 30 seconds.

## Webhooks

### Creating a Webhook
Webhooks allow CloudScale to push real-time events to your endpoints.
1. Navigate to **Settings > Webhooks > Add Webhook**.
2. Enter your HTTPS endpoint URL (HTTP endpoints are not accepted for security).
3. Select which events to subscribe to (e.g., `deployment.completed`, `alert.triggered`).
4. CloudScale generates a **secret key** for signature verification — store it securely.

### Webhook Signature Verification
Every webhook payload is signed with HMAC-SHA256 using your secret key.
- Check the `X-CloudScale-Signature` header on incoming requests.
- Compute: `HMAC-SHA256(secret, request_body_bytes)` and compare in constant time.
- Reject any request where signatures do not match.

Example (Python):
```python
import hashlib, hmac
def verify_signature(secret: str, body: bytes, signature: str) -> bool:
    expected = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)
```

### Webhook Retry Policy
CloudScale retries failed webhook deliveries with exponential backoff: 5s, 30s, 2m, 10m, 1h.
After 5 failed attempts, the webhook is marked **failed** and you receive an email alert.

### Webhook Events
| Event | Description |
|-------|-------------|
| `deployment.started` | A deployment pipeline has begun |
| `deployment.completed` | A deployment completed successfully |
| `deployment.failed` | A deployment failed |
| `alert.triggered` | A monitoring alert was triggered |
| `member.invited` | A new member was invited |
| `member.removed` | A member was removed from the workspace |

## Rate Limits for Integrations
Integration API calls from CloudScale to external services count toward those services' rate limits, not CloudScale's. If your external service rate-limits CloudScale, integration events may be delayed — not lost.

## Disconnecting an Integration
Go to **Settings > Integrations**, find the connected service, click **Disconnect**. All associated webhooks and automation triggers are paused. Your data is not deleted.

## Troubleshooting Integrations
- **OAuth error "redirect_uri_mismatch"**: Clear your browser cache and try again. If persistent, contact support.
- **Webhook not receiving events**: Verify your endpoint returns HTTP 2xx within 5 seconds. Check your firewall allows inbound requests from CloudScale IPs (documented at [docs.cloudscale.io/ips](https://docs.cloudscale.io/ips)).
- **Integration shows "Reconnect Required"**: Refresh the OAuth token by clicking **Reconnect**. This happens if you revoke permissions on the third-party service.
