# Carpe Facta

What medical papers claim, one claim at a time, each tied to the exact words in the paper. Live at https://carpefacta.org

**Early test:** 50 papers on ARFID, pica and related feeding problems, read by AI. No medical expert has reviewed them. Not medical advice.

- `papers/`, `data/`: the pages and the records, built by `tools/build.py`
- `RULES.md`: the record format and wording rules
- `mcp/worker.js`: the MCP server at https://mcp.carpefacta.org/mcp (read-only, no sign-in)

Found a mistake? Open an issue with the claim link.

## License

Records and pages: CC BY 4.0, free to reuse with credit. Short quotes keep the license of the paper they come from. See `LICENSE`.
