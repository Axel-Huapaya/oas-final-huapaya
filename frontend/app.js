const $ = (id) => document.getElementById(id);

async function api(url, method = "GET", body) {
  const res = await fetch(url, { method, headers: { "Content-Type": "application/json" }, body: body && JSON.stringify(body) });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(typeof data.detail === "string" ? data.detail : `error ${res.status}`);
  return data;
}

function tabla(id, filas) {
  const t = $(id);
  t.replaceChildren();
  if (!filas.length) return;
  const fila = (valores, tag) => {
    const tr = t.insertRow();
    for (const v of valores) {
      const c = document.createElement(tag);
      c.textContent = v;
      tr.appendChild(c);
    }
  };
  fila(Object.keys(filas[0]), "th");
  filas.forEach((f) => fila(Object.values(f), "td"));
}

async function refrescar() {
  for (const n of ["repuestos", "ordenes", "notificaciones"]) {
    try { tabla(n, await api(`/api/${n}`)); } catch (e) { $("msg").textContent = `${n}: ${e.message}`; }
  }
}

async function enviar(form, accion) {
  form.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    try {
      await accion(Object.fromEntries(new FormData(form)));
      $("msg").textContent = "Operación realizada";
      form.reset();
    } catch (e) { $("msg").textContent = e.message; }
    refrescar();
  });
}

document.querySelectorAll("form[data-url]").forEach((f) => enviar(f, (d) => api(f.dataset.url, "POST", d)));
enviar($("uso"), (d) => api(`/api/ordenes/${d.orden}/repuestos`, "POST", { repuesto_id: d.repuesto_id, cantidad: d.cantidad }));
enviar($("estado"), (d) => api(`/api/ordenes/${d.orden}/estado`, "PATCH", { estado: d.estado }));
async function verVersion() {
  try {
    const v = await api("/api/ordenes/version");
    $("version").textContent = `${v.mensaje} · ${v.version}`;
  } catch { $("version").textContent = ""; }
}
verVersion();
setInterval(verVersion, 5000);
refrescar();
setInterval(refrescar, 5000);
