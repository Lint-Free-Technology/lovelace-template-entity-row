from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright


@pytest.fixture
def page():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        page.set_content("<html><body></body></html>")
        # Stand in for Home Assistant's state renderer, which supplies localized
        # state and units through its own context in newer frontend versions.
        page.evaluate("""() => {
          customElements.define('hui-generic-entity-row', class extends HTMLElement {
            static get styles() { return []; }
          });
          customElements.define('state-display', class extends HTMLElement {
            set stateObj(value) {
              this.textContent = value.state === 'off' ? 'Off' : `${value.state} °C`;
            }
          });
        }""")
        bundle = Path(__file__).resolve().parent.parent / "dist/template-entity-row.js"
        page.add_script_tag(content=bundle.read_text())
        yield page
        browser.close()


def test_state_rendering_without_hass_formatter(page):
    results = page.evaluate("""async () => {
      const row = document.createElement('template-entity-row');
      const entity = { entity_id: 'sensor.temperature', state: '21',
        attributes: { friendly_name: 'Temperature', unit_of_measurement: '°C' } };
      row.hass = { states: { [entity.entity_id]: entity } };
      row.config = { entity: entity.entity_id };
      document.body.appendChild(row);
      await row.updateComplete;
      const state = () => row.shadowRoot.querySelector('.state').textContent.trim();
      const values = [state()];
      row.config = { entity: entity.entity_id, active: true };
      await row.updateComplete;
      values.push(state());
      row.config = { entity: entity.entity_id, state: 'custom' };
      await row.updateComplete;
      values.push(state());
      row.config = { entity: entity.entity_id, state: 'custom', state_display: 'Display' };
      await row.updateComplete;
      values.push(state());
      row.config = { entity: entity.entity_id, state_display: '' };
      await row.updateComplete;
      values.push(state());
      row.hass = { states: { [entity.entity_id]: { ...entity, state: 'off' } } };
      row.config = { entity: entity.entity_id };
      await row.updateComplete;
      values.push(state());
      return values;
    }""")
    assert results == ["21 °C", "21 °C", "custom", "Display", "", "Off"]
