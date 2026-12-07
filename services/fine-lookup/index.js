// Fictional amounts for the classroom demonstration.
const rates = new Map([["PARKING", 200], ["SIGNAL", 500]]);

module.exports = async function (context, req) {
  const code = String(req.query?.violation || "").trim().toUpperCase();
  if (!rates.has(code)) {
    context.res = { status: 400, body: { error: "Choose PARKING or SIGNAL." } };
    return;
  }
  context.res = { status: 200, body: { code, amount: rates.get(code), currency: "INR" } };
};
