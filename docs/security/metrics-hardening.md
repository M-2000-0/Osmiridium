# /metrics Hardening

## The foot-gun

`/metrics` is auth-exempt because Prometheus scrapes usually do not carry an API
key.

That is convenient internally. It is dangerous if the endpoint is reachable on any
interface a third party can touch.

Even without payload contents, cardinality leaks — active sessions, participants,
request counts — are not nothing.

## Rule

`/metrics` is for internal scrape only.

If the server might be exposed, it must warn at startup and the operator docs must
say so plainly.

## What we do in v0.1

- Keep `/metrics` on a bind that operators can fence.
- Emit a startup warning when the bind is not localhost and no firewall/interface
  hint is present.
- Document the recommendation: scrape internally, do not expose `/metrics` to the
  open internet.
- Keep the auth-exemption only where the deploy model makes it safe.

## What counts as done

- Startup warning present when the risky bind is detected.
- Operator copy says: do not expose `/metrics`; put it behind internal network.
- This is a config/bind decision as much as a code decision, so the final state
  depends on how you run the API in practice.

## What we do not claim

- We do not claim `/metrics` is safe on a public interface.
- We do not claim auth exemption is fine everywhere. It is a scrape convention,
  not a security boundary by itself.

## Explicit decision needed

The policy is clear. The remaining decision is the exact runtime behavior:

- Do you want a startup warning when the bind is public with no firewall hint?
- Do you want the default bind documentation to be explicit about scraping only
  internally?

Pick one and make the deploy docs and code tell the same story.
