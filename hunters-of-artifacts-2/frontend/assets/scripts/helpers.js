// Helper function for easier html elements creation
function createElement(type, props) {
    const element = document.createElement(type);

    for (let prop in props) {
        if(prop === "className") {
            props["class"] = props["className"];
            prop = "class";
        }
        element.setAttribute(prop, props[prop]);
    }

    return element;
}

function showDialog({ title, text = "", rows = [], okLabel = "OK", cancelLabel = null }) {
    const dialog = document.querySelector("#message-modal");
    const okButton = document.querySelector("#message-ok");
    const cancelButton = document.querySelector("#message-cancel");
    const rowList = document.querySelector("#message-rows");

    document.querySelector("#message-title").textContent = title;
    document.querySelector("#message-text").textContent = text;

    rowList.innerHTML = "";
    for (const [label, value] of rows) {
        const row = createElement("div");
        const dt = createElement("dt");
        const dd = createElement("dd");
        dt.textContent = label;
        dd.textContent = value;
        row.append(dt, dd);
        rowList.append(row);
    }

    okButton.textContent = okLabel;
    cancelButton.textContent = cancelLabel ?? "";
    cancelButton.hidden = cancelLabel === null;

    return new Promise((resolve) => {
        dialog.addEventListener("close", () => resolve(dialog.returnValue === "ok"), { once: true });
        dialog.returnValue = "";
        dialog.showModal();
        okButton.focus();
    });
}
