// window-measure capture flow — plain JS, no build step, no framework.
// See DESIGN.md for the visual direction this implements.

(() => {
  "use strict";

  // Change this to the deployed backend URL before sharing a real link.
  // For Vercel deployment, use relative path "/api" (routes to serverless function)
  // For local dev, set window.WINDOW_MEASURE_API_BASE = "http://localhost:8000" in console
  const API_BASE = window.WINDOW_MEASURE_API_BASE || (
    window.location.hostname === "localhost"
      ? "http://localhost:8000"
      : "/api"
  );

  const STEP_ORDER = ["instructions", "opening-type", "capture", "tap-points", "details", "loading", "results"];
  // Step strip only shows progress through the steps the customer actively
  // works through (loading/results render their own full-screen state).
  const STEP_STRIP_STEPS = ["instructions", "opening-type", "capture", "tap-points", "details"];

  const RECTANGLE_POINTS = [
    { key: "top_left", label: "Tap the TOP-LEFT corner of the opening" },
    { key: "top_right", label: "Tap the TOP-RIGHT corner" },
    { key: "bottom_right", label: "Tap the BOTTOM-RIGHT corner" },
    { key: "bottom_left", label: "Tap the BOTTOM-LEFT corner" },
  ];

  const ARCH_POINTS = [
    { key: "bottom_left", label: "Tap the BOTTOM-LEFT corner (where the straight side meets the sill/floor)" },
    { key: "bottom_right", label: "Tap the BOTTOM-RIGHT corner" },
    { key: "left_springline", label: "Tap where the LEFT side stops being straight and starts to curve" },
    { key: "right_springline", label: "Tap where the RIGHT side starts to curve" },
    { key: "apex", label: "Tap the very TOP of the curve" },
  ];

  const MAX_EXTRA_ARCH_POINTS = 3;

  /** @type {{
   *   openingType: 'rectangle'|'arch'|null,
   *   image: HTMLImageElement|null,
   *   naturalWidth: number, naturalHeight: number,
   *   displayScale: number,
   *   points: Record<string, {x:number,y:number}>,
   *   extraArchPoints: {x:number,y:number}[],
   *   pointOrder: string[],
   * }} */
  const state = {
    openingType: null,
    image: null,
    naturalWidth: 0,
    naturalHeight: 0,
    displayScale: 1,
    points: {},
    extraArchPoints: [],
    pointOrder: [],
  };

  // ---------- screen management ----------

  function showScreen(name) {
    document.querySelectorAll(".screen").forEach((el) => {
      el.hidden = el.dataset.screen !== name;
    });
    renderStepStrip(name);
    window.scrollTo(0, 0);
  }

  function renderStepStrip(currentName) {
    const strip = document.getElementById("stepStrip");
    const inner = document.getElementById("stepStripInner");
    const idx = STEP_STRIP_STEPS.indexOf(currentName);
    if (idx === -1) {
      strip.hidden = true;
      return;
    }
    strip.hidden = false;
    inner.innerHTML = "";
    STEP_STRIP_STEPS.forEach((_, i) => {
      const seg = document.createElement("div");
      seg.className = "step-strip__segment";
      seg.dataset.state = i < idx ? "done" : i === idx ? "current" : "upcoming";
      inner.appendChild(seg);
    });
  }

  function showError(message) {
    const banner = document.getElementById("errorBanner");
    banner.textContent = message;
    banner.hidden = false;
    clearTimeout(showError._t);
    showError._t = setTimeout(() => { banner.hidden = true; }, 6000);
  }

  // ---------- step 1 -> 2: instructions ----------

  document.querySelectorAll("[data-next]").forEach((btn) => {
    btn.addEventListener("click", () => {
      if (btn.id === "startOverBtn") resetState();
      showScreen(btn.dataset.next);
    });
  });

  function resetState() {
    state.openingType = null;
    state.image = null;
    state.points = {};
    state.extraArchPoints = [];
    state.pointOrder = [];
    document.getElementById("photoInput").value = "";
    document.getElementById("customerReference").value = "";
  }

  // ---------- step 2: opening type ----------

  document.querySelectorAll("[data-opening-type]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.openingType = btn.dataset.openingType;
      state.pointOrder = state.openingType === "rectangle" ? RECTANGLE_POINTS : ARCH_POINTS;
      const hint = document.getElementById("captureHint");
      hint.textContent = state.openingType === "arch"
        ? "Make sure the WHOLE arch (both straight sides and the curve) and the marker card are visible in the frame."
        : "Make sure the whole opening AND the marker card are visible in the frame. Hold your phone as level and straight-on as you can.";
      showScreen("capture");
    });
  });

  // ---------- step 3: capture photo ----------

  const photoInput = document.getElementById("photoInput");
  photoInput.addEventListener("change", async () => {
    const file = photoInput.files && photoInput.files[0];
    if (!file) return;
    try {
      const dataUrl = await readFileAsDataURL(file);
      const img = await loadImage(dataUrl);
      state.image = img;
      state.naturalWidth = img.naturalWidth;
      state.naturalHeight = img.naturalHeight;
      state.points = {};
      state.extraArchPoints = [];
      beginTapping();
    } catch (e) {
      showError("Could not load that photo. Try again.");
    }
  });

  function readFileAsDataURL(file) {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => resolve(reader.result);
      reader.onerror = reject;
      reader.readAsDataURL(file);
    });
  }

  function loadImage(src) {
    return new Promise((resolve, reject) => {
      const img = new Image();
      img.onload = () => resolve(img);
      img.onerror = reject;
      img.src = src;
    });
  }

  // ---------- step 4: tap points ----------

  const canvas = document.getElementById("tapCanvas");
  const ctx = canvas.getContext("2d");

  function beginTapping() {
    layoutCanvas();
    drawCanvas();
    updateTapInstruction();
    showScreen("tap-points");
  }

  function layoutCanvas() {
    const stage = document.getElementById("tapStage") || canvas.parentElement;
    const maxWidth = Math.min(window.innerWidth - 32, 720);
    const maxHeight = window.innerHeight * 0.7;
    const scale = Math.min(maxWidth / state.naturalWidth, maxHeight / state.naturalHeight, 1);
    state.displayScale = scale;
    canvas.width = state.naturalWidth;
    canvas.height = state.naturalHeight;
    canvas.style.width = `${Math.round(state.naturalWidth * scale)}px`;
    canvas.style.height = `${Math.round(state.naturalHeight * scale)}px`;
  }

  function drawCanvas() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.drawImage(state.image, 0, 0, canvas.width, canvas.height);

    const orderedTapped = state.pointOrder
      .map((p) => state.points[p.key])
      .filter(Boolean)
      .concat(state.extraArchPoints);

    // Connect tapped points with lines in tap order (visual confirmation of the shape being traced).
    if (orderedTapped.length > 1) {
      ctx.strokeStyle = "#e8971c";
      ctx.lineWidth = Math.max(2, canvas.width / 400);
      ctx.beginPath();
      orderedTapped.forEach((pt, i) => {
        if (i === 0) ctx.moveTo(pt.x, pt.y);
        else ctx.lineTo(pt.x, pt.y);
      });
      ctx.stroke();
    }

    const dotR = Math.max(6, canvas.width / 150);
    orderedTapped.forEach((pt, i) => {
      ctx.fillStyle = "#e8971c";
      ctx.beginPath();
      ctx.arc(pt.x, pt.y, dotR, 0, Math.PI * 2);
      ctx.fill();
      ctx.lineWidth = Math.max(1, dotR / 4);
      ctx.strokeStyle = "#12213a";
      ctx.stroke();
      ctx.fillStyle = "#12213a";
      ctx.font = `${Math.max(14, canvas.width / 60)}px "IBM Plex Mono", monospace`;
      ctx.fillText(String(i + 1), pt.x + dotR + 4, pt.y - dotR - 4);
    });
  }

  function nextRequiredPoint() {
    return state.pointOrder.find((p) => !state.points[p.key]);
  }

  function allRequiredPointsTapped() {
    return state.pointOrder.every((p) => state.points[p.key]);
  }

  function updateTapInstruction() {
    const instrEl = document.getElementById("tapInstruction");
    const confirmBtn = document.getElementById("confirmPointsBtn");
    const extraBtn = document.getElementById("addExtraArchPointBtn");

    const next = nextRequiredPoint();
    if (next) {
      instrEl.textContent = next.label;
      confirmBtn.hidden = true;
      extraBtn.hidden = true;
    } else if (state.openingType === "arch" && state.extraArchPoints.length < MAX_EXTRA_ARCH_POINTS) {
      instrEl.textContent = "All required points placed. Tap more points along the curve for a more accurate fit, or continue.";
      confirmBtn.hidden = false;
      extraBtn.hidden = false;
    } else {
      instrEl.textContent = "All points placed. Check they look right, then continue.";
      confirmBtn.hidden = false;
      extraBtn.hidden = true;
    }
  }

  let addingExtraArchPoint = false;

  canvas.addEventListener("click", (e) => {
    const rect = canvas.getBoundingClientRect();
    const scaleX = canvas.width / rect.width;
    const scaleY = canvas.height / rect.height;
    const x = (e.clientX - rect.left) * scaleX;
    const y = (e.clientY - rect.top) * scaleY;

    const next = nextRequiredPoint();
    if (next) {
      state.points[next.key] = { x, y };
    } else if (addingExtraArchPoint && state.extraArchPoints.length < MAX_EXTRA_ARCH_POINTS) {
      state.extraArchPoints.push({ x, y });
      addingExtraArchPoint = false;
    } else {
      return; // nothing to place right now
    }
    drawCanvas();
    updateTapInstruction();
  });

  document.getElementById("addExtraArchPointBtn").addEventListener("click", () => {
    addingExtraArchPoint = true;
    document.getElementById("tapInstruction").textContent = "Tap a point along the curve";
  });

  document.getElementById("undoPointBtn").addEventListener("click", () => {
    if (state.extraArchPoints.length > 0) {
      state.extraArchPoints.pop();
    } else {
      // remove the last-filled required point in pointOrder
      for (let i = state.pointOrder.length - 1; i >= 0; i--) {
        const key = state.pointOrder[i].key;
        if (state.points[key]) { delete state.points[key]; break; }
      }
    }
    drawCanvas();
    updateTapInstruction();
  });

  document.getElementById("retakePhotoBtn").addEventListener("click", () => {
    state.points = {};
    state.extraArchPoints = [];
    photoInput.value = "";
    showScreen("capture");
  });

  document.getElementById("confirmPointsBtn").addEventListener("click", () => {
    if (!allRequiredPointsTapped()) return;
    showScreen("details");
  });

  window.addEventListener("resize", () => {
    if (state.image && !document.querySelector('[data-screen="tap-points"]').hidden) {
      layoutCanvas();
      drawCanvas();
    }
  });

  // ---------- step 5: details + submit ----------

  document.getElementById("submitBtn").addEventListener("click", submitJob);

  document.getElementById("backToPointsBtn").addEventListener("click", () => {
    // Lets the customer recover from a rejected submission (e.g. "no marker
    // detected" or bad points) without reloading the whole page and losing
    // their opening-type selection.
    if (state.image) {
      layoutCanvas();
      drawCanvas();
      updateTapInstruction();
      showScreen("tap-points");
    } else {
      showScreen("capture");
    }
  });

  async function submitJob() {
    if (!state.image || !allRequiredPointsTapped()) {
      showError("Something's missing. Please go back and finish tapping the points.");
      return;
    }
    showScreen("loading");

    try {
      const blob = await imageToJpegBlob(state.image);
      const payload = buildPointsPayload();

      const form = new FormData();
      form.append("photo", blob, "photo.jpg");
      form.append("points", JSON.stringify(payload));

      const res = await fetch(`${API_BASE}/api/measure`, { method: "POST", body: form });
      const body = await res.json().catch(() => ({}));

      if (!res.ok) {
        showScreen("details");
        if (res.status >= 500) {
          // Server/config errors (e.g. storage misconfiguration) are
          // operator problems, not the customer's — never surface raw
          // internal detail (env var names, stack info) to them.
          console.error("window-measure server error:", res.status, body.detail);
          showError("Something went wrong on our end. Please try again in a moment.");
        } else {
          // 4xx errors from this API are written to be human-readable and
          // actionable (e.g. "no marker detected — retake photo") — safe
          // and useful to show directly.
          showError(body.detail || `Please check your photo and points, then try again (${res.status}).`);
        }
        return;
      }

      renderResults(body);
      showScreen("results");
    } catch (e) {
      showScreen("details");
      showError("Could not reach the server. Check your connection and try again.");
    }
  }

  function imageToJpegBlob(img) {
    return new Promise((resolve, reject) => {
      const c = document.createElement("canvas");
      c.width = img.naturalWidth;
      c.height = img.naturalHeight;
      c.getContext("2d").drawImage(img, 0, 0);
      c.toBlob((blob) => (blob ? resolve(blob) : reject(new Error("toBlob failed"))), "image/jpeg", 0.92);
    });
  }

  function buildPointsPayload() {
    const customerReference = document.getElementById("customerReference").value.trim() || null;
    const base = { opening_type: state.openingType, customer_reference: customerReference };

    if (state.openingType === "rectangle") {
      return {
        ...base,
        corners: RECTANGLE_POINTS.map((p) => state.points[p.key]),
      };
    }
    return {
      ...base,
      bottom_left: state.points.bottom_left,
      bottom_right: state.points.bottom_right,
      left_springline: state.points.left_springline,
      right_springline: state.points.right_springline,
      apex: state.points.apex,
      extra_arch_points: state.extraArchPoints,
    };
  }

  // ---------- step 6: results ----------

  function renderResults(result) {
    const el = document.getElementById("resultsContent");
    el.innerHTML = "";

    const badge = document.createElement("div");
    badge.className = "confidence-badge";
    badge.dataset.band = result.confidence_band;
    badge.textContent = `Confidence: ${result.confidence_band.toUpperCase()} (${result.confidence_score}/100)`;
    el.appendChild(badge);

    if (result.flagged_for_verification) {
      const notice = document.createElement("div");
      notice.className = "flag-notice";
      const reasons = (result.flag_reasons || []).map((r) => `<li>${escapeHtml(r)}</li>`).join("");
      notice.innerHTML = `<strong>This job is flagged for on-site verification.</strong>
        The photo/measurement didn't meet our accuracy threshold. Reasons:<ul>${reasons || "<li>See diagnostics</li>"}</ul>`;
      el.appendChild(notice);
    }

    const table = document.createElement("div");
    table.className = "dimensions-table";
    dimensionRows(result).forEach(([label, value]) => {
      const row = document.createElement("div");
      row.className = "dimensions-row";
      row.innerHTML = `<span class="dimensions-row__label">${escapeHtml(label)}</span><span class="dimensions-row__value">${escapeHtml(value)}</span>`;
      table.appendChild(row);
    });
    el.appendChild(table);

    if (result.annotated_image_url) {
      const wrap = document.createElement("div");
      wrap.className = "annotated-image-wrap";
      const img = document.createElement("img");
      img.src = result.annotated_image_url;
      img.alt = "Your photo with the measured boundary and dimensions overlaid";
      wrap.appendChild(img);
      el.appendChild(wrap);
    }

    const jobRef = document.createElement("p");
    jobRef.className = "hint";
    jobRef.textContent = `Job reference: ${result.job_id}`;
    el.appendChild(jobRef);

    el.appendChild(buildCalculatorPanel(result));
  }

  // ---------- results: materials calculator ----------

  const CALC_MATERIALS = {
    tiles: { label: "Tiles", unitNoun: "tile", lengthLabel: "Tile length (mm)", widthLabel: "Tile width (mm)", defaults: { length: 300, width: 300 } },
    flooring: { label: "Flooring", unitNoun: "plank/box face", lengthLabel: "Plank length (mm)", widthLabel: "Plank width (mm)", defaults: { length: 1200, width: 150 } },
    paint: { label: "Paint", unitNoun: "litre", lengthLabel: null, widthLabel: null, defaults: { coverage: 10, coats: 2 } },
  };

  function buildCalculatorPanel(result) {
    const wrap = document.createElement("div");
    wrap.className = "paper-surface calc-panel";

    wrap.innerHTML = `
      <h2>Calculate materials</h2>
      <p class="lede">Turn this measurement into a material quantity. Estimates only. Confirm quantities and coverage rates with your supplier before ordering.</p>
      <label class="field-label" for="calcMaterial">Material</label>
      <select class="text-field" id="calcMaterial">
        <option value="tiles">Wall/floor tiles</option>
        <option value="flooring">Flooring (planks/tiles sold by size)</option>
        <option value="paint">Paint</option>
      </select>
      <div class="calc-fields" id="calcPieceFields">
        <div>
          <label class="field-label" for="calcUnitLength" id="calcUnitLengthLabel">Tile length (mm)</label>
          <input class="text-field" type="number" inputmode="decimal" min="1" step="any" id="calcUnitLength" value="300">
        </div>
        <div>
          <label class="field-label" for="calcUnitWidth" id="calcUnitWidthLabel">Tile width (mm)</label>
          <input class="text-field" type="number" inputmode="decimal" min="1" step="any" id="calcUnitWidth" value="300">
        </div>
      </div>
      <div class="calc-fields" id="calcPaintFields" hidden>
        <div>
          <label class="field-label" for="calcCoverage">Coverage (m² per litre)</label>
          <input class="text-field" type="number" inputmode="decimal" min="0.1" step="any" id="calcCoverage" value="10">
        </div>
        <div>
          <label class="field-label" for="calcCoats">Coats</label>
          <input class="text-field" type="number" inputmode="decimal" min="0.1" step="any" id="calcCoats" value="2">
        </div>
      </div>
      <label class="field-label" for="calcWaste">Waste allowance (%)</label>
      <input class="text-field" type="number" inputmode="decimal" min="0" max="100" step="any" id="calcWaste" value="10">
      <button class="btn btn--primary" id="calcBtn" type="button">Calculate</button>
      <div class="calc-result" id="calcResult" aria-live="polite"></div>
    `;

    const materialSelect = wrap.querySelector("#calcMaterial");
    const pieceFields = wrap.querySelector("#calcPieceFields");
    const paintFields = wrap.querySelector("#calcPaintFields");
    const lengthLabel = wrap.querySelector("#calcUnitLengthLabel");
    const widthLabel = wrap.querySelector("#calcUnitWidthLabel");
    const lengthInput = wrap.querySelector("#calcUnitLength");
    const widthInput = wrap.querySelector("#calcUnitWidth");
    const resultBox = wrap.querySelector("#calcResult");

    function syncMaterialFields() {
      const m = CALC_MATERIALS[materialSelect.value];
      const isPaint = materialSelect.value === "paint";
      pieceFields.hidden = isPaint;
      paintFields.hidden = !isPaint;
      if (!isPaint) {
        lengthLabel.textContent = m.lengthLabel;
        widthLabel.textContent = m.widthLabel;
        lengthInput.value = m.defaults.length;
        widthInput.value = m.defaults.width;
      }
    }
    materialSelect.addEventListener("change", syncMaterialFields);
    syncMaterialFields();

    wrap.querySelector("#calcBtn").addEventListener("click", async () => {
      const materialType = materialSelect.value;
      const payload = {
        opening_type: result.opening_type,
        dimensions_mm: result.dimensions_mm,
        material_type: materialType,
        waste_pct: parseFloat(wrap.querySelector("#calcWaste").value) || 0,
      };
      if (materialType === "paint") {
        payload.coverage_sqm_per_litre = parseFloat(wrap.querySelector("#calcCoverage").value);
        payload.coats = parseFloat(wrap.querySelector("#calcCoats").value);
      } else {
        payload.unit_length_mm = parseFloat(lengthInput.value);
        payload.unit_width_mm = parseFloat(widthInput.value);
      }

      const btn = wrap.querySelector("#calcBtn");
      btn.disabled = true;
      resultBox.textContent = "";
      try {
        const res = await fetch(`${API_BASE}/api/calculate`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        const body = await res.json().catch(() => ({}));
        if (!res.ok) {
          showError(body.detail || "Could not calculate materials. Check your inputs and try again.");
          return;
        }
        const qty = Number.isInteger(body.quantity) ? body.quantity : body.quantity.toFixed(1);
        const b = body.breakdown || {};
        const extra = materialType === "paint"
          ? `${b.litres_exact} L needed before rounding, ${b.coats} coat(s) at ${b.coverage_sqm_per_litre} m²/L`
          : `${b.net_pieces} needed before waste, each ${b.unit_length_mm}×${b.unit_width_mm} mm`;
        resultBox.innerHTML = `
          <div class="calc-result__qty">You need about <strong>${qty} ${escapeHtml(body.unit)}</strong></div>
          <div class="calc-result__detail">${escapeHtml(extra)} · ${escapeHtml(String(body.area_sqm))} m² + ${escapeHtml(String(body.waste_pct))}% waste</div>
        `;
      } catch (e) {
        showError("Could not reach the server. Check your connection and try again.");
      } finally {
        btn.disabled = false;
      }
    });

    return wrap;
  }

  function dimensionRows(result) {
    const d = result.dimensions_mm;
    if (result.opening_type === "rectangle") {
      return [
        ["Width", `${d.width_mm} mm`],
        ["Height", `${d.height_mm} mm`],
      ];
    }
    return [
      ["Radius", `${d.radius_mm.from_direct_points} mm`],
      ["Springline width", `${d.springline_width_mm.from_direct_points} mm`],
      ["Rise", `${d.rise_mm.from_direct_points} mm`],
      ["Jamb height", `${d.jamb_height_mm} mm`],
    ];
  }

  function escapeHtml(str) {
    const div = document.createElement("div");
    div.textContent = String(str);
    return div.innerHTML;
  }

  // ---------- init ----------

  showScreen("instructions");
})();
