# Specification

## Feature
Add a `/stats` command to the chat bot that displays:
- Total orders processed
- Overall pass rate
- Orders processed per model

## Implementation Details
1. Update the message handling logic (e.g., in `engine/chat_api.py` or `engine/chat_harness.py`) to intercept the `/stats` command.
2. Calculate the statistics from the existing orders data source (database, JSON, or in-memory store).
3. Format the statistics into a readable text response.
4. Return the formatted string when `/stats` is received.