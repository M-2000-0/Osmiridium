# Buyer Trust Pack — Draft

This is the bundle you hand a skeptical buyer who has been burned by other
platforms. It should answer the questions that matter before they ask them.

## 1. What it is

Osmiridium is a multi-party computation platform. Parties hold additive shares of
private values; MACs prove nobody cheated; the coordinator sees nothing — and
neither do we.

One-line story: compute together, trust no one.

## 2. What we cannot see

The coordinator never sees private inputs. It only ever sees additive shares and
MACs. There is no telemetry by default. The claim is falsifiable, not
advertising.

## 3. How trust is enforced

- MAC verification is the product moment. That is what “trust no one” means in
  practice.
- Transport should be encrypted; the default posture is documented and must not be
  misrepresented.
- Secrets zeroize on drop. Secrets are not logged.
- Audit log is Blake3-committed.

## 4. License posture

Source-available under BUSL-1.1, not open source.
Commercial use beyond BUSL-1.1 requires a separate license.
See `docs/commercial/BUSL_TERMS.md`.

## 5. Audit posture

This is alpha. Not audited yet.
If you need an audit before you rely on it, that is a reasonable requirement, not
a gotcha.
See `docs/audit/` for the audit scope and RFP draft when ready.

## 6. Erasure and exit

You can leave with your data in open formats.
`DELETE /sessions/:id` removes a session from memory and its persisted file.
Erasure metadata stays in the audit log because integrity requires it.
Backups and SIEM exports rotate per retention policy and are out of scope of the
endpoint.
Be plain about that instead of overpromising.

## 7. Known limitations

- Alpha.
- Not audited.
- Erasure does not reach your backups.
- Custom circuits over REST are not the primary path in this version.
- Transport default posture is documented; do not assume it is the strongest
  posture unless it is.

## 8. How to verify

- Read the threat model.
- Read the architecture.
- Read the API spec.
- Run the demo.
- Ask for the audit when you need it.

## 9. What a buyer should take from this

We are not asking you to trust us on vibes. The interesting claims are the ones
you can check: shares, MACs, audit log, license terms, and the absence of hidden
telemetry.

---

This draft is placeholder copy until the commercial/legal wording and audit
posture are finalized.
