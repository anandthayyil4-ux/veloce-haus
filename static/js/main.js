/* Veloce Haus — Client-Side Interactivity (EMI Calculator + UI Tabs) */

(function () {
  "use strict";

  function formatINR(num) {
    const n = Math.round(Number(num) || 0);
    return "₹" + n.toLocaleString("en-IN");
  }

  // Reusable EMI calculator binding
  function initEmiWidget(widget) {
    const priceInput = widget.querySelector("[data-emi-price]");
    const downSlider = widget.querySelector("[data-emi-down]");
    const rateSlider = widget.querySelector("[data-emi-rate]");
    const tenureSlider = widget.querySelector("[data-emi-tenure]");
    const presetSelect = widget.querySelector("[data-emi-preset]");

    const outMonthly = widget.querySelector("[data-out-monthly]");
    const outDown = widget.querySelector("[data-out-down]");
    const outDownPct = widget.querySelector("[data-out-down-pct]");
    const outRate = widget.querySelector("[data-out-rate]");
    const outTenure = widget.querySelector("[data-out-tenure]");
    const outLoan = widget.querySelector("[data-out-loan]");
    const outInterest = widget.querySelector("[data-out-interest]");
    const outTotal = widget.querySelector("[data-out-total]");

    if (!priceInput || !downSlider || !rateSlider || !tenureSlider) return;

    function recalc() {
      const price = Math.max(0, Number(priceInput.value) || 0);
      const downPct = Number(downSlider.value);
      const annualRate = Number(rateSlider.value);
      const months = Number(tenureSlider.value);

      const downAmt = price * (downPct / 100);
      const principal = Math.max(0, price - downAmt);
      const r = annualRate / 12 / 100;

      let emi = 0;
      if (principal > 0 && months > 0) {
        if (r === 0) emi = principal / months;
        else emi = (principal * r * Math.pow(1 + r, months)) / (Math.pow(1 + r, months) - 1);
      }
      const totalPayable = emi * months;
      const interest = Math.max(0, totalPayable - principal);

      if (outMonthly) outMonthly.textContent = formatINR(emi) + " / mo";
      if (outDown) outDown.textContent = formatINR(downAmt);
      if (outDownPct) outDownPct.textContent = downPct + "%";
      if (outRate) outRate.textContent = annualRate.toFixed(1) + "% p.a.";
      if (outTenure) outTenure.textContent = months + " mo (" + (months / 12).toFixed(1).replace(/\.0$/, "") + " yrs)";
      if (outLoan) outLoan.textContent = formatINR(principal);
      if (outInterest) outInterest.textContent = formatINR(interest);
      if (outTotal) outTotal.textContent = formatINR(totalPayable + downAmt);
    }

    [priceInput, downSlider, rateSlider, tenureSlider].forEach((el) => el.addEventListener("input", recalc));
    if (presetSelect) {
      presetSelect.addEventListener("change", () => {
        if (presetSelect.value) {
          priceInput.value = presetSelect.value;
          recalc();
        }
      });
    }
    recalc();
  }

  document.querySelectorAll("[data-emi-widget]").forEach(initEmiWidget);

  // Action tabs on car detail page (Book Test Drive vs Reserve / Buy)
  document.querySelectorAll("[data-tab-target]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = btn.getAttribute("data-tab-target");
      document.querySelectorAll("[data-tab-target]").forEach((b) => b.classList.toggle("active", b === btn));
      document.querySelectorAll("[data-tab-pane]").forEach((pane) => {
        pane.hidden = pane.getAttribute("data-tab-pane") !== target;
      });
    });
  });
})();
