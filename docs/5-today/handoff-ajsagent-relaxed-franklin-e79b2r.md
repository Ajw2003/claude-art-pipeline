# Handoff: generated reference views

## What the work is for
aj wants the art gate to accept generated reference images beside real ones, and a script that makes one image per needed view of an asset with Google's image model.

## Where it stands
Built and passing `verify.py` (177 of 177): the gate check in `artlib._check_part`, the GENERATED badge in `sheet.py`, `scripts/generate_reference.py` and the addendum in `spec-template.md` and `art-brief-spec`. aj chose an API key, the default views, and one real image required per part.

## The next step
Save the Gemini key for `generativelanguage.googleapis.com` (the credential form refused the `x-goog-api-key` header, so aj may need to add it in the environment settings, or set `GEMINI_API_KEY` locally). Then run `generate_reference.py` on the first asset and look at the images.

## What is unverified
A real image request has never run. The model name `gemini-2.5-flash-image`, billing and free-tier limits, and whether sending the front image keeps later views consistent are unchecked.

## Issue numbers
None opened.
