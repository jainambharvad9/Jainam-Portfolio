# Contact form email delivery

The contact form accepts validated visitor inquiries and sends them to one
configured recipient. It is unavailable until the selected transport has
credentials. No API key or app password belongs in GitHub.

## Free Render: HTTPS email API

Create a Resend account using your confirmed receiving email address. Create a
sending-only API key and store it directly in the Render Dashboard's Environment
section for the portfolio web service. Do not place it in source or share it in
chat.

Set these environment variables, preserving all unrelated variables:

- CONTACT_TRANSPORT=resend
- CONTACT_RECIPIENT=<your verified recipient address>
- CONTACT_FROM_EMAIL=Portfolio <onboarding@resend.dev>
- RESEND_API_KEY=<your own sending-only API key>

The onboarding sender is restricted to the Resend account's own address and
is for testing. Use a verified sending domain and a matching sender address
for general production delivery. No visitor confirmation or marketing email is sent.

## Optional Gmail SMTP

SMTP is blocked on Render Free. On an eligible paid instance use
CONTACT_TRANSPORT=smtp, CONTACT_RECIPIENT, EMAIL_HOST_USER, and a newly
generated EMAIL_HOST_PASSWORD. Never commit the password. SMTP is TLS on port 587.

## Verification

Run the Django tests (no actual email is sent) and deploy. Submit a clearly
labeled test inquiry, then confirm its delivery in the recipient inbox. The
website reports success only when the selected provider acknowledges the send,
not when the inbox has independently confirmed final delivery.
