from pathlib import Path

from playwright.sync_api import Page


def test_row_registers_and_renders(page: Page):
    page.set_content("<html><body></body></html>")
    page.evaluate("""() => {
      customElements.define('hui-generic-entity-row', class extends HTMLElement {
        static get styles() { return []; }
      });
    }""")
    bundle = Path(__file__).resolve().parent.parent / "dist/template-entity-row.js"
    page.add_script_tag(path=str(bundle))
    result = page.evaluate("""async () => {
      const row = document.createElement('template-entity-row');
      row.hass = { states: {} };
      row.config = { name: 'Example', state_display: 'Ready' };
      document.body.appendChild(row);
      await row.updateComplete;
      return {
        registered: !!customElements.get('template-entity-row'),
        name: row.shadowRoot.querySelector('.info').textContent.trim(),
        state: row.shadowRoot.querySelector('.state').textContent.trim(),
      };
    }""")
    assert result == {"registered": True, "name": "Example", "state": "Ready"}
