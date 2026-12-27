# HTTP caching in short
`max-age=N`: the response stays fresh for N seconds after it was generated.
`no-cache`: the response may be stored, but it must be revalidated with the server before each reuse.
`no-store`: the response must not be stored.
