const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { join } = require("node:path");
const { test } = require("node:test");
const { runInNewContext } = require("node:vm");

const source = readFileSync(join(__dirname, "../static/theme.js"), "utf8");

function boot({ colorScheme, storage = new Map(), blocked = false }) {
    const root = { dataset: {} };
    let click;
    const button = {
        dataset: { light: "Light", dark: "Dark" },
        addEventListener(_name, handler) { click = handler; },
    };
    runInNewContext(source, {
        document: {
            documentElement: root,
            querySelector: () => button,
            addEventListener(_name, handler) { handler(); },
        },
        localStorage: {
            getItem(key) { if (blocked) throw Error("blocked"); return storage.get(key); },
            setItem(key, value) { if (blocked) throw Error("blocked"); storage.set(key, value); },
        },
        matchMedia: () => ({ matches: colorScheme === "dark" }),
    });
    return { root, button, click };
}

test("switches both ways and retains the choice after reload", () => {
    const storage = new Map();
    const initial = boot({ colorScheme: "light", storage });
    assert.equal(initial.root.dataset.theme, "light");
    assert.equal(initial.button.textContent, "Dark");
    initial.click();
    assert.equal(initial.root.dataset.theme, "dark");
    assert.equal(initial.button.textContent, "Light");
    const reload = boot({ colorScheme: "light", storage });
    assert.equal(reload.root.dataset.theme, "dark");
    reload.click();
    assert.equal(reload.root.dataset.theme, "light");
});

test("falls back to the system preference when storage is blocked or invalid", () => {
    const blocked = boot({ colorScheme: "dark", blocked: true });
    assert.equal(blocked.root.dataset.theme, "dark");
    blocked.click();
    assert.equal(blocked.root.dataset.theme, "light");
    const invalid = boot({ colorScheme: "dark", storage: new Map([["student-success-theme", "other"]]) });
    assert.equal(invalid.root.dataset.theme, "dark");
});
