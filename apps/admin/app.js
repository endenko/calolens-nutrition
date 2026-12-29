const $ = (id) => document.getElementById(id);

function adminHeaders() {
  return {
    "Content-Type": "application/json",
    "X-Admin-Key": $("admin-key").value.trim(),
  };
}

function setBanner(msg, isError = false) {
  const el = $("status-banner");
  el.textContent = msg;
  el.classList.toggle("error", isError);
}

async function fetchJson(url, opts = {}) {
  const resp = await fetch(url, opts);
  if (!resp.ok) {
    const errText = await resp.text();
    throw new Error(`${resp.status}: ${errText}`);
  }
  return resp.json();
}

async function loadOverviewAndHealth() {
  const [health, ready, ov] = await Promise.all([
    fetchJson("/health"),
    fetchJson("/ready"),
    fetchJson("/api/v1/admin/overview", { headers: adminHeaders() }),
  ]);
  $("kpi-foods").textContent = ov.foods_total;
  $("kpi-verified").textContent = ov.foods_verified;
  $("kpi-pending").textContent = ov.foods_pending_review;
  $("kpi-cats").textContent = ov.food_categories;
  $("kpi-meals").textContent = ov.meals_confirmed;
  $("kpi-models").textContent = ov.model_versions;
  setBanner(
    `API v${health.version} (${health.environment}) · Ready: ${ready.status} · ` +
    `Supabase: ${ready.checks.supabase} · AI: ${ready.checks.ai_vlm_provider} ` +
    `(model: ${ready.checks.ai_model_version ?? "none"})`
  );
}

async function loadFoods(query = "") {
  let items = [];
  if (query) {
    const data = await fetchJson(`/api/v1/foods/search?q=${encodeURIComponent(query)}&limit=50`);
    items = data.items;
  } else {
    let page = 1;
    let totalPages = 1;
    while (page <= totalPages) {
      const data = await fetchJson(`/api/v1/foods?page=${page}&page_size=100`);
      items.push(...data.items);
      totalPages = data.pagination?.total_pages ?? 1;
      page += 1;
    }
  }
  const tbody = $("foods-tbody");
  tbody.innerHTML = "";
  for (const f of items) {
    const tr = document.createElement("tr");
    const kcal = f.nutrients_per_100g?.calories_kcal ?? "null";
    const nextStatus = f.verification_status === "verified" ? "pending_review" : "verified";
    const btnLabel = f.verification_status === "verified" ? "Bỏ xác minh" : "Xác minh";
    tr.innerHTML = `
      <td><code>${f.food_id}</code></td>
      <td>${f.name_vi}</td>
      <td>${f.category ?? "—"}</td>
      <td>${kcal}</td>
      <td>${f.data_source}</td>
      <td><span class="badge ${f.verification_status}">${f.verification_status}</span></td>
      <td><button class="btn-sm" data-id="${f.food_id}" data-next="${nextStatus}">${btnLabel}</button></td>
    `;
    tr.querySelector("button").addEventListener("click", async () => {
      try {
        await fetchJson(`/api/v1/admin/foods/${encodeURIComponent(f.food_id)}/verify`, {
          method: "PATCH",
          headers: adminHeaders(),
          body: JSON.stringify({ verification_status: nextStatus }),
        });
        await Promise.all([loadFoods($("food-search").value.trim()), loadOverviewAndHealth(), loadAudit()]);
      } catch (e) {
        setBanner(`Lỗi cập nhật trạng thái: ${e.message}`, true);
      }
    });
    tbody.appendChild(tr);
  }
}

async function loadModels() {
  const data = await fetchJson("/api/v1/admin/model-versions", { headers: adminHeaders() });
  const ul = $("models-list");
  ul.innerHTML = data.items.length
    ? data.items
        .map(
          (m) =>
            `<li><span><strong>${m.model_name}</strong> v${m.version} · ${m.task_type}</span>` +
            `<span>${m.license ?? "unknown"}</span></li>`
        )
        .join("")
    : "<li>Chưa có phiên bản mô hình nào được đăng ký.</li>";
}

async function loadAudit() {
  const data = await fetchJson("/api/v1/admin/audit-logs?limit=30", { headers: adminHeaders() });
  const ul = $("audit-list");
  ul.innerHTML = data.items.length
    ? data.items
        .map(
          (a) =>
            `<li><span><strong>${a.action}</strong> (${a.entity_type}:${a.entity_id ?? "—"})</span>` +
            `<span>${a.created_at}</span></li>`
        )
        .join("")
    : "<li>Chưa có bản ghi kiểm toán nào.</li>";
}

async function loadFeedback() {
  const data = await fetchJson("/api/v1/admin/feedback?limit=30", { headers: adminHeaders() });
  const ul = $("feedback-list");
  ul.innerHTML = data.items.length
    ? data.items
        .map(
          (f) =>
            `<li><span><strong>[${f.category}]</strong> ${f.message}</span>` +
            `<span>${f.created_at}</span></li>`
        )
        .join("")
    : "<li>Chưa có phản hồi người dùng.</li>";
}

async function refreshAll() {
  try {
    await Promise.all([
      loadOverviewAndHealth(),
      loadFoods($("food-search").value.trim()),
      loadModels(),
      loadAudit(),
      loadFeedback(),
    ]);
  } catch (e) {
    setBanner(`Không thể tải dữ liệu admin: ${e.message}`, true);
  }
}

document.querySelectorAll(".tab").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab").forEach((b) => b.classList.remove("active"));
    document.querySelectorAll(".panel").forEach((p) => p.classList.remove("active"));
    btn.classList.add("active");
    $(`panel-${btn.dataset.tab}`).classList.add("active");
  });
});

$("btn-refresh").addEventListener("click", refreshAll);
$("food-search").addEventListener("input", (e) => loadFoods(e.target.value.trim()));
$("model-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    await fetchJson("/api/v1/admin/model-versions", {
      method: "POST",
      headers: adminHeaders(),
      body: JSON.stringify({
        model_name: $("m-name").value.trim(),
        version: $("m-version").value.trim(),
        task_type: $("m-task").value.trim(),
        license: $("m-license").value.trim() || null,
      }),
    });
    e.target.reset();
    await Promise.all([loadModels(), loadOverviewAndHealth(), loadAudit()]);
  } catch (err) {
    setBanner(`Lỗi đăng ký model: ${err.message}`, true);
  }
});

refreshAll();
