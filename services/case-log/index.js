const { createHmac } = require("node:crypto");

// One event per case and reference. Replaying an event cannot create an extra row.
module.exports = async function (context, req) {
  const { caseId, eventId } = req.body || {};
  const validId = value => typeof value === "string" && /^[A-Z0-9-]{1,32}$/.test(value);
  if (!validId(caseId) || !validId(eventId)) {
    context.res = { status: 400, body: { error: "Use 1–32 uppercase letters, digits or hyphens for caseId and eventId." } };
    return;
  }

  const account = process.env.TABLE_ACCOUNT;
  const table = "CaseEvents";
  const date = new Date().toUTCString();
  try {
    // Azure Table Shared Key Lite signs the date and the canonical resource.
    const signature = createHmac("sha256", Buffer.from(process.env.TABLE_KEY, "base64"))
      .update(date + "\n/" + account + "/" + table).digest("base64");
    const response = await fetch(process.env.TABLE_ENDPOINT + table, {
      method: "POST",
      headers: {
        Authorization: "SharedKeyLite " + account + ":" + signature,
        "x-ms-date": date,
        "x-ms-version": "2019-02-02",
        DataServiceVersion: "3.0",
        MaxDataServiceVersion: "3.0",
        "Content-Type": "application/json",
        Accept: "application/json;odata=nometadata",
        Prefer: "return-no-content"
      },
      body: JSON.stringify({ PartitionKey: caseId, RowKey: eventId, EventType: "FINE_VIEWED" })
    });
    if (response.status === 409) {
      const failure = await response.json();
      if (failure["odata.error"]?.code === "EntityAlreadyExists") {
        context.res = { status: 200, body: { caseId, eventId, recorded: "already exists" } };
        return;
      }
    }
    if (!response.ok) throw new Error("Storage HTTP " + response.status);
    context.res = { status: 201, body: { caseId, eventId, recorded: "created" } };
  } catch (error) {
    context.log.error("Case event write failed", error.message);
    context.res = { status: 503, body: { error: "Could not confirm the write. Retry with the same IDs." } };
  }
};
