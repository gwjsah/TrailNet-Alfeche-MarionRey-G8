// TrailNet progressive enhancement. Every page works without this file;
// it only adds menus, tabs, the star input, the delete modal and form hints.
// Hiding/showing uses the `hidden` attribute (CSS: [hidden] { display: none }).

// 1. Dropdown menus (profile menu, mobile drawer): click to toggle, Esc / outside click to close
function setupMenu(triggerSel, panelSel) {
    const trigger = document.querySelector(triggerSel);
    const panel = document.querySelector(panelSel);
    if (!trigger || !panel) return;

    const setOpen = (open) => {
        panel.hidden = !open;
        trigger.setAttribute('aria-expanded', String(open));
    };

    trigger.addEventListener('click', (e) => {
        e.stopPropagation();
        setOpen(panel.hidden);
    });
    document.addEventListener('click', (e) => {
        if (!panel.contains(e.target) && !trigger.contains(e.target)) setOpen(false);
    });
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') { setOpen(false); trigger.focus(); }
    });
}
setupMenu('[data-menu-trigger]', '[data-menu-panel]');
setupMenu('[data-drawer-trigger]', '[data-drawer]');

// 2. Tabs: buttons carry data-tab, panels carry data-tab-panel
document.querySelectorAll('[data-tabs]').forEach((group) => {
    const buttons = group.querySelectorAll('[data-tab]');
    const panels = document.querySelectorAll('[data-tab-panel]');
    buttons.forEach((btn) => {
        btn.addEventListener('click', () => {
            buttons.forEach((b) => b.setAttribute('aria-selected', String(b === btn)));
            panels.forEach((p) => { p.hidden = p.dataset.tabPanel !== btn.dataset.tab; });
        });
    });
});

// 3. Star input: buttons mirror the real <select name="rating"> (which still works without JS)
document.querySelectorAll('[data-star-input]').forEach((picker) => {
    const field = picker.closest('.field');
    const select = field?.querySelector('select');
    if (!select) return;

    const buttons = picker.querySelectorAll('[data-value]');
    const paint = () => buttons.forEach((b) => {
        b.classList.toggle('star-input__btn--on', Number(b.dataset.value) <= Number(select.value));
        b.setAttribute('aria-pressed', String(Number(b.dataset.value) === Number(select.value)));
    });

    buttons.forEach((b) => b.addEventListener('click', () => { select.value = b.dataset.value; paint(); }));
    field.classList.add('field--stars-enhanced');
    paint();
});

// 4. Delete confirmation modal (forms opt in with data-confirm="message")
const modal = document.querySelector('[data-modal]');
if (modal) {
    const message = modal.querySelector('[data-modal-message]');
    const accept = modal.querySelector('[data-modal-accept]');
    const cancel = modal.querySelector('[data-modal-cancel]');
    let pending = null;
    let opener = null;

    const close = () => { modal.hidden = true; pending = null; opener?.focus(); };

    document.querySelectorAll('form[data-confirm]').forEach((form) => {
        form.addEventListener('submit', (e) => {
            if (form.dataset.confirmed) return;
            e.preventDefault();
            pending = form;
            opener = document.activeElement;
            message.textContent = form.dataset.confirm;
            modal.hidden = false;
            cancel.focus();
        });
    });

    accept.addEventListener('click', () => {
        if (!pending) return;
        pending.dataset.confirmed = 'true';
        pending.submit();
    });
    cancel.addEventListener('click', close);
    modal.addEventListener('click', (e) => { if (e.target === modal) close(); });

    // Esc closes; Tab cycles between the two buttons so focus stays inside
    document.addEventListener('keydown', (e) => {
        if (modal.hidden) return;
        if (e.key === 'Escape') close();
        if (e.key === 'Tab') {
            e.preventDefault();
            (document.activeElement === cancel ? accept : cancel).focus();
        }
    });
}

// 5. Dismissible toasts
document.querySelectorAll('[data-toast-close]').forEach((btn) => {
    btn.addEventListener('click', () => btn.closest('.toast')?.remove());
});

// 6. Trail directory: instant client-side sort + skeleton while a filter submits
const sortSelect = document.querySelector('[data-sort]');
const grid = document.querySelector('[data-trail-grid]');
if (sortSelect && grid) {
    sortSelect.addEventListener('change', () => {
        const key = sortSelect.value;
        const cards = [...grid.children].sort((a, b) =>
            key === 'name'
                ? a.dataset.name.localeCompare(b.dataset.name)
                : Number(b.dataset[key]) - Number(a.dataset[key]));
        cards.forEach((c) => grid.appendChild(c));
    });
}

const filterForm = document.querySelector('[data-filter-form]');
const skeleton = document.querySelector('[data-skeleton]');
if (filterForm && skeleton && grid) {
    filterForm.addEventListener('submit', () => { grid.hidden = true; skeleton.hidden = false; });
}

// 7. Sign-up requirement checklists: light up each rule as the rider types.
// Advisory only; the server remains the source of truth.
const RULES = {
    username: {
        length: (v) => v.length >= 3 && v.length <= 30,
        alnum: (v) => /^[A-Za-z0-9]+$/.test(v),
    },
    password: {
        length: (v) => v.length >= 8,
        upper: (v) => /[A-Z]/.test(v),
        lower: (v) => /[a-z]/.test(v),
        number: (v) => /[0-9]/.test(v),
        special: (v) => /[^A-Za-z0-9]/.test(v),
    },
};

document.querySelectorAll('[data-hints]').forEach((list) => {
    const rules = RULES[list.dataset.hints];
    const input = document.getElementById(list.dataset.for);
    if (!rules || !input) return;
    const update = () => list.querySelectorAll('[data-rule]').forEach((item) => {
        item.classList.toggle('hints__item--met', rules[item.dataset.rule](input.value));
    });
    input.addEventListener('input', update);
    update();
});
