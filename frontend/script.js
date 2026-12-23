const $ = (id) => document.getElementById(id);
const form = $("form");
const whoFields = ["gender", "Partner", "Dependents"];
const accountFields = ["Contract", "PaperlessBilling", "PaymentMethod"];
const internetExtras = ["OnlineSecurity", "OnlineBackup", "DeviceProtection",
  "TechSupport", "StreamingTV", "StreamingMovies"];
const pretty = (name) => name.replace(/([a-z])([A-Z])/g, "$1 $2");

async function loadOptions() {
  const options = await (await fetch("/options")).json();
  for (const [name, values] of Object.entries(options)) {
    const label = document.createElement("label");
    const select = document.createElement("select");
    select.name = name;
    values.forEach((v) => select.add(new Option(v, v)));
    label.append(pretty(name), select);
    const group = whoFields.includes(name) ? "who"
      : accountFields.includes(name) ? "account" : "services";
    $(group).append(label);
  }
  syncServices();
}

// Stop impossible combinations, such as tech support without internet
function lock(name, off, offValue) {
  const select = form.elements[name];
  if (off) select.value = offValue;
  else if (select.value === offValue) select.value = "No";
  select.disabled = off;
}

function syncServices() {
  const noNet = form.elements.InternetService.value === "No";
  internetExtras.forEach((n) => lock(n, noNet, "No internet service"));
  lock("MultipleLines", form.elements.PhoneService.value === "No", "No phone service");
}
form.addEventListener("change", syncServices);

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  // read elements directly so locked fields are included
  const body = {};
  for (const el of form.elements) if (el.name) body[el.name] = el.value;
  $("verdict").textContent = "Checking…";
  try {
    const res = await fetch("/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    if (!res.ok) throw new Error();
    show(await res.json());
  } catch {
    $("verdict").textContent = "Could not get a result. Check the values and that the server is running.";
  }
});

function show(r) {
  const percent = Math.round(r.probability * 100);
  document.querySelector("aside").classList.toggle("high", r.high_risk);
  $("score").textContent = percent + "%";
  $("fill").style.width = percent + "%";
  $("mark").style.cssText = `display:block;left:${r.threshold * 100}%`;
  $("verdict").textContent = r.high_risk
    ? "High risk. Consider a retention offer." : "Low risk. No action needed now.";
  $("reasons").replaceChildren(...r.reasons.map((x) => {
    const li = document.createElement("li");
    const title = document.createElement("b");
    const value = x.field === "SeniorCitizen" ? (x.value === "1" ? "Yes" : "No") : x.value;
    title.textContent = `${pretty(x.field)}: ${value}`;
    const effect = document.createElement("span");
    effect.className = x.impact > 0 ? "up" : "down";
    effect.textContent = x.impact > 0 ? "Raises the risk" : "Lowers the risk";
    li.append(title, effect);
    return li;
  }));
}

loadOptions().catch(() => ($("verdict").textContent = "Could not load the form. Start the server and refresh."));
