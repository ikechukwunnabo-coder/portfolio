(function () {
  var buttons = Array.prototype.slice.call(document.querySelectorAll(".filters button"));
  var entries = Array.prototype.slice.call(document.querySelectorAll(".entry"));
  var count = document.getElementById("visible-count");

  if (!buttons.length || !entries.length) return;

  function applyFilter(filter) {
    var shown = 0;

    entries.forEach(function (entry) {
      var tools = (entry.getAttribute("data-tools") || "").split(/\s+/);
      var visible = filter === "all" || tools.indexOf(filter) !== -1;
      entry.hidden = !visible;
      if (visible) shown += 1;
    });

    buttons.forEach(function (button) {
      button.setAttribute("aria-pressed", String(button.getAttribute("data-filter") === filter));
    });

    if (count) count.textContent = String(shown);
  }

  buttons.forEach(function (button) {
    button.addEventListener("click", function () {
      applyFilter(button.getAttribute("data-filter"));
    });
  });
})();
