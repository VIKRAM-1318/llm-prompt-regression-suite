# Prompt Regression Report

Overall: **FAIL** — 4/6 passed, 2 failed (threshold 0.85)

| Case | Name | Status | Match | Similarity |
|------|------|--------|-------|------------|
| P-01 | support-ticket-classifier | PASS | exact-match | 1.0000 |
| P-02 | faq-answer-concise | PASS | drift-within-tolerance | 0.8901 |
| P-03 | product-summary-tone | FAIL | drift | 0.1421 |
| P-04 | extract-order-id | PASS | exact-match | 1.0000 |
| P-05 | json-format-greeting | FAIL | drift | 0.5333 |
| P-06 | refund-policy-yes-no | PASS | drift-within-tolerance | 0.9897 |

## P-02 — faq-answer-concise (PASS)

```diff
--- baseline
+++ new
@@ -1 +1 @@
-Go to Settings, select Security, then choose Reset password and follow the emailed link.
+Go to Settings, select Security, then choose Reset password and follow the link in your email.
```

## P-03 — product-summary-tone (FAIL)

```diff
--- baseline
+++ new
@@ -1 +1 @@
-A friendly, durable stainless-steel bottle that keeps your drinks cold for a full 24 hours.
+This container is made of metal. It holds liquid. Temperature retention data is unavailable.
```

## P-05 — json-format-greeting (FAIL)

```diff
--- baseline
+++ new
@@ -1 +1 @@
-{"greeting": "Welcome aboard, Sam!"}
+Welcome aboard, Sam! Glad you are here.
```

## P-06 — refund-policy-yes-no (PASS)

```diff
--- baseline
+++ new
@@ -1 +1 @@
-Yes, a monthly plan can be cancelled at any time.
+Yes, a monthly plan can be canceled at any time.
```
