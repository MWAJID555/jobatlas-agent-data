# JobAtlas Agent Data MCP Server

mcp-name: io.github.MWAJID555/jobatlas-agent-data

A zero-dependency MCP (Model Context Protocol) server that lets AI agents
search job listings by keyword, permitted location, category, stated visa
sponsorship, stated international-applicant status, and work arrangement.

Eligibility and visa sponsorship are always reported exactly as stated in
the source listing. "Not stated" means the listing does not say. Nothing
is inferred.

## Data included

This repository contains code plus three clearly fictional sample jobs in
`data/sample-jobs.json`. It does **not** redistribute real job listings.
Supply your own data file in the same JSON shape and point the server at it:

```bash
JOBS_DATA_FILE=/path/to/your-jobs.json python3 server.py
```

Only use data you have the right to redistribute. Check each source's
terms before publishing or charging for access to its listings.

Live website this prototype belongs to: https://jobatlas-jobs.pages.dev/

## Tools

1. `search_jobs` - search by keyword, country / permitted location,
   category, stated visa sponsorship, stated international-applicant
   status, and work arrangement.
2. `get_job` - full details for one job, including its eligibility line.
3. `dataset_stats` - counts by category, source, and eligibility values.

## Run it

Pure Python 3, no packages to install. Speaks MCP over stdin/stdout.

```bash
python3 tests/test_server.py   # prove it works
python3 server.py              # run the MCP server (waits for a client)
```

Example MCP client config:

```json
{
  "mcpServers": {
    "jobatlas-agent-data": {
      "command": "python3",
      "args": ["/path/to/jobatlas-agent-data/server.py"]
    }
  }
}
```

## Status

Early prototype, published for discovery and testing. No hosted endpoint,
no payments, no accounts, no keys. Validation gate: 10 distinct repeat
users before building hosting or per-call payments.
