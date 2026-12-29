// Blocks changes under infra/prod/. Exit code 2 stops the tool call.
const { tool_input } = await Bun.stdin.json();
const path = String(tool_input?.file_path ?? "").replaceAll("\\", "/");
if (path.includes("/infra/prod/")) {
  console.error("infra/prod/ is off limits. Change infra/staging/ and ask for a review.");
  process.exit(2);
}
