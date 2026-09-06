# API Integration Guide

## REST API Overview
The CloudScale REST API is accessible at `https://api.cloudscale.io/v1`. All endpoints require Bearer Token Authentication in the request header:
`Authorization: Bearer <YOUR_API_KEY>`

## Rate Limits
Rate limits are enforced per API key based on subscription tier:
- **Starter Plan**: 60 requests per minute (max 1,000/day).
- **Pro Plan**: 600 requests per minute (max 50,000/day).
- **Enterprise Plan**: 3,000 requests per minute (custom daily quota).

When a rate limit is exceeded, the server returns HTTP status `429 Too Many Requests` along with a `Retry-After` header indicating the waiting period in seconds.

## Webhooks Integration
CloudScale can deliver real-time events to your server endpoints via webhooks.
- Webhook signatures are signed using HMAC-SHA256 with your secret key. Verify the `X-CloudScale-Signature` header on incoming payloads to ensure authenticity.
- Webhook deliveries are retried up to 5 times with exponential backoff if your endpoint returns a non-2xx status code.
