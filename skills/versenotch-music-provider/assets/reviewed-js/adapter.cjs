// Function body loaded by ReviewedWorker. The packer binds the source ID.
return saved => async (op, input) => {
  if (op === "probe") return {abi: 3, provider: "plugin.__VN_MANIFEST_ID__"}
  // Supply a real, authorized account flow before submitting for review.
  return {error: "unavailable"}
}
