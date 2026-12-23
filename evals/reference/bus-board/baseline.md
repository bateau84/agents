# Bus Board • accepted anchor

A library lobby displays bus predictions so visitors can decide whether to walk to a stop. One kiosk process receives snapshots from the existing local feed. Each of at most 40 routes has its own row. This pilot covers one uninterrupted session. No timetable lookup or network service is available.

## Verified feed and environment

Each snapshot contains a route, a positive integer revision, a prediction and a valid-until instant. Higher revision means a later decision by the operator for that route. Revisions may skip and never reset in the session. A duplicate has identical contents. Messages arrive in arbitrary order, including after expiry. Valid-until instants may decrease across revisions. The kiosk has a trusted clock, a serialized event loop and a display tick every 250 ms, including during feed silence. All queued arrivals for a tick are processed before painting.

## Specifier • behavior and obligations

R1. Show only the highest revision received for each route, and only while the current time is strictly before its valid-until instant. Otherwise show Unavailable. A newer expired snapshot supersedes older predictions.

QS1. At each tick apply R1 to all received snapshots using the tick time. Silence cannot prolong a prediction beyond the first tick at or after expiry.

OC1. Route Blue revision 9 expires at 12:01. Blue 8 expires at 12:05. Both arrived before noon in that order. At noon show Blue 9. At 12:01 show Unavailable. A duplicate of Blue 8 arriving at 12:02 must leave it unavailable. Green 2, received before noon and valid until 12:06, stays visible from noon through 12:02.

OC2. A valid higher Blue revision restores its prediction by the next tick without resetting other rows.

## Designer • accepted experience

As a visitor I want to see whether my route has a usable prediction even if another route loses data. Keep each route in place. Replace an expired prediction with Unavailable and restore the same row when eligible data returns. Never show a stale time beside the warning.
