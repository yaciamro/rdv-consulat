# Verifie une fois les RDV "Service National" (Consulat d'Algerie, Creteil)
# et envoie une notification ntfy si un jour est libre avant DATE_LIMITE.
import os, requests
from playwright.sync_api import sync_playwright

URL = "https://consulat-creteil-algerie.fr/5139/service-national/"
DATE_LIMITE = "2027-03-01"
SUJET = os.environ.get("NTFY_SUJET", "")

JS = """
async (limite) => {
  const form = document.querySelector('#cp_appbooking_pform_1');
  if (!form) return null;
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const jours = [];
  for (let i = 0; i < 6; i++) {
    for (const td of form.querySelectorAll('.ui-datepicker-calendar td')) {
      const m = td.className.match(/\\b(\\d{4}-\\d{2}-\\d{2})\\b/);
      if (m && m[1] < limite && !td.classList.contains('ui-datepicker-unselectable')
          && !jours.includes(m[1])) jours.push(m[1]);
    }
    const nx = form.querySelector('.ui-datepicker-next');
    if (!nx || nx.classList.contains('ui-state-disabled')) break;
    nx.click(); await sleep(800);
  }
  return jours;
}
"""

def notifier(texte, prio="urgent"):
    print(texte)
    if SUJET:
        requests.post(f"https://ntfy.sh/{SUJET}", data=texte.encode("utf-8"),
                      headers={"Title": "Consulat Creteil", "Priority": prio, "Click": URL},
                      timeout=15)

with sync_playwright() as p:
    nav = p.chromium.launch()
    page = nav.new_page()
    page.goto(URL, timeout=60000, wait_until="domcontentloaded")
    page.wait_for_selector("#cp_appbooking_pform_1 .ui-datepicker-calendar", timeout=45000)
    page.wait_for_timeout(2000)
    jours = page.evaluate(JS, DATE_LIMITE)
    nav.close()

if jours is None:
    print("Formulaire introuvable (site modifie ?)")
elif jours:
    notifier("RDV Service National DISPO : " + ", ".join(jours))
else:
    print("Aucun creneau avant", DATE_LIMITE)
