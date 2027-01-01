# WP-V3-01 Manual Browser Acceptance Checklist

**Purpose:** Let an owner verify the rendered local assessment UI in an ordinary Edge or Chrome browser. This procedure does not record a pass until the outcome is actually observed.

**Safety:** Use synthetic data only. Keep both services on loopback. Do not enter patient information or treat recorded outcomes as clinical advice. State is temporary: a refresh or service restart loses the displayed result.

## Startup and readiness

Open two PowerShell windows from the repository.

**Window 1 — API, from the repository root:**

    $env:PYTHONPATH = 'backend/src'
    python -m pharma_expert.api.local_server --port 8000

Expected startup line: Local assessment API listening on http://127.0.0.1:8000

**Window 2 — frontend, from frontend/:**

    npm run dev -- --host 127.0.0.1 --port 5173 --strictPort

Expected Vite address: http://127.0.0.1:5173/. Open that address in Edge or Chrome. The UI sends /api/assessments to the loopback API through Vite's /api proxy. Do not change either bind address.

Optional readiness check in a separate PowerShell window:

    Invoke-RestMethod http://127.0.0.1:5173/api/status

Expected: status ready, storage temporary_request_only, and an educational/non-clinical notice. This confirms readiness and proxy routing only; it does not count as browser acceptance evidence.

## Scenario A — Valid assessment

**Preconditions:** Both services are running as above; application is open at http://127.0.0.1:5173/.

**Steps:**

1. Enter the following synthetic values in the visible form:
   - Claim statement: Synthetic example claim for manual UI acceptance.
   - Evidence summary: Synthetic example source summary; not a real study.
   - Source title: Synthetic Example Source
   - Source URI: https://example.test/wp-v3-01-source
   - Retrieved at: choose any valid local date/time in the date-time picker.
   - Source locator (optional): section 1
   - Outcome: Insufficient evidence
   - Uncertainty: High
   - Rationale: This synthetic source alone is insufficient to establish the example claim.
2. Click **Record assessment** once.

**Expected observable result:** A **Recorded result** section appears without a blank page or crash. It includes the exact claim statement; outcome insufficient_evidence; uncertainty high; assessment status and rationale; and not_validated scientific substantiation. Under **Linked evidence**, the synthetic summary, source title, retrieved date/time, optional locator, and source URI appear. The result notice says evidence links do not establish scientific or clinical validity. The page also shows: Educational and non-clinical use only. Recorded claims and evidence are not validated scientific or clinical conclusions. The temporary-state notice remains visible. Confirm the result text matches the submitted values and no scientific/clinical validation is claimed.

**Outcome (check one):** [ ] PASS  [ ] FAIL  [ ] NOT VERIFIED

Actual observed result / notes: ______________________________________________

Evidence path (screenshot or notes, if captured): _____________________________

## Scenario B — Invalid or incomplete input

**Preconditions:** Services running; reload the page to start with an empty form and no prior result.

**Steps:**

1. Leave **Claim statement** blank. Fill all the other required text fields with harmless synthetic values; use a valid URI such as https://example.test/wp-v3-01-invalid; select a retrieval date/time; and leave assessment selectors at their defaults or choose any listed values.
2. Click **Record assessment**.

**Expected observable result:** The browser's required-field validation prevents submission, focuses or identifies the missing **Claim statement**, and the form remains usable. No **Recorded result** is shown and no successful assessment is implied. This checks the actual HTML required rule; it is client-side validation and should not send a request. If the browser does not block the submission, record the actual behavior as FAIL and capture it rather than assuming server validation occurred.

**Outcome (check one):** [ ] PASS  [ ] FAIL  [ ] NOT VERIFIED

Actual observed result / notes: ______________________________________________

Evidence path (screenshot or notes, if captured): _____________________________

## Scenario C — API unavailable during submission

**Preconditions:** Both services running. Keep the API terminal (Window 1) separate from the Vite terminal. Start from a clean page; fill a complete valid synthetic form using Scenario A values.

**Steps:**

1. Stop only the API process started for this checklist by pressing **Ctrl+C** in Window 1. Confirm the API terminal has returned to its prompt. Leave Vite running.
2. In the browser, click **Record assessment**.
3. Observe the page. Then restart the API using the same command in Window 1 and wait for its loopback startup line before any further request.

**Expected observable result:** Submission ends with no **Recorded result** section representing the failed attempt. A visible alert/error appears with the message: “The assessment service is unavailable. Check that the local API is running and try again.” The page remains interactive and the form can be used after the API restarts. The source clears the current result when a submission begins, so if testing from a page that already showed a result, verify it is removed and the error is displayed rather than leaving it represented as current.

**Cleanup:** Stop the API and Vite processes started for this test with **Ctrl+C** in their respective terminals. Confirm http://127.0.0.1:8000 and http://127.0.0.1:5173 no longer respond before considering cleanup complete. Do not terminate other processes by name or PID.

**Outcome (check one):** [ ] PASS  [ ] FAIL  [ ] NOT VERIFIED

Actual observed result / notes: ______________________________________________

Evidence path (screenshot or notes, if captured): _____________________________

## Acceptance record

Date/time and browser/version: ________________________________________________

Observer: ___________________________________________________________________

All outcomes above remain unchecked until the owner performs the steps and records actual observations. A checklist or API readiness response alone does not establish V3-R03 or WP-V3-01 browser acceptance.
