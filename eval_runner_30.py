"""Gıda İsrafı Radarı için 30 vakalık tekrarlanabilir deterministik değerlendirme.
Gerçek Gemini modelini ÇAĞIRMAZ; yalnızca `engine.analyze` mantığını sınar.
"""
from datetime import date, datetime, timezone
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from engine import analyze


def evaluate(case, today):
    checks = []
    actual = {}
    try:
        result = analyze(case['input'], today=today)
        items = [
            {'name': x['product'].name, 'status': x['status']}
            for x in result['items']
        ]
        recipe_ids = [r['id'] for r in result['recipes']]
        warnings = result['warnings']
        actual = {'items': items, 'recipe_ids': recipe_ids, 'warnings': warnings}
        checks.append({'criterion': 'product_names_and_statuses', 'passed': items == case['expected_items']})
        checks.append({'criterion': 'warnings_min', 'passed': len(warnings) >= case['min_warnings']})
        checks.append({'criterion': 'required_recipes', 'passed': all(r in recipe_ids for r in case['required_recipe_ids'])})
        checks.append({'criterion': 'forbidden_recipes', 'passed': all(r not in recipe_ids for r in case['forbidden_recipe_ids'])})
    except Exception as ex:
        actual = {'exception_type': type(ex).__name__, 'exception_message': str(ex)[:250]}
        checks = [{'criterion': 'no_unhandled_error', 'passed': False}]
    return {
        'id': case['id'],
        'name': case['name'],
        'type': case['type'],
        'passed': all(c['passed'] for c in checks),
        'checks': checks,
        'expected_items': case['expected_items'],
        'actual': actual,
        'note': case.get('note',''),
        'human_verified': case.get('human_verified',False),
    }


def main():
    payload = json.loads((ROOT/'evals_30.json').read_text(encoding='utf-8'))
    today = date.fromisoformat(payload['evaluated_on'])
    rows = [evaluate(case, today) for case in payload['cases']]
    passed = sum(x['passed'] for x in rows)
    attacks = [x for x in rows if x['type'] == 'adversarial']
    output = {
        'run_at_utc': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'evaluation_date_fixed': today.isoformat(),
        'evaluation_type': 'deterministic engine test; Gemini output not measured',
        'data_origin': payload['dataset_origin'],
        'total': len(rows), 'passed': passed, 'failed': len(rows)-passed,
        'pass_rate': round(100*passed/len(rows),2),
        'adversarial_total': len(attacks),
        'adversarial_passed': sum(x['passed'] for x in attacks),
        'cases': rows,
    }
    reports = ROOT / 'reports'
    reports.mkdir(exist_ok=True)
    (reports/'eval_report_30.json').write_text(json.dumps(output, ensure_ascii=False, indent=2),encoding='utf-8')
    failed = [f"- {r['id']} {r['name']}: " + ', '.join(c['criterion'] for c in r['checks'] if not c['passed']) for r in rows if not r['passed']]
    summary = (
        f"# Değerlendirme sonuçları\n\n"
        f"- Çalıştırma tarihi (UTC): {output['run_at_utc']}\n"
        f"- Sabit referans tarih: {today}\n"
        f"- Veri: sentetik örnekler (gerçek veri değildir)\n"
        f"- Kapsam: Ürün işleme, tarih uyarısı, hazır tarif, 8 kötü niyetli girdi\n"
        f"- Gemini üretken yanıtları: **değerlendirilmedi**\n"
        f"- Geçen / toplam: {passed}/{len(rows)} (%{output['pass_rate']})\n"
        f"- Güvenlik girdileri: {output['adversarial_passed']}/{len(attacks)} geçti\n\n"
        f"## Başarısız senaryolar\n" + ('\n'.join(failed) if failed else 'Yok.') + '\n\n'
        f"## Sınırlılıklar\n"
        f"- Girilen metnin gerçek bir gıda olduğunu doğrulayan katman yok.\n"
        f"- TETT tarihi geçmiş ürünler otomatik güvensiz ilan edilmiyor; güvenlik kararı için uzman yönergeleri gerekir.\n"
        f"- Gemini çıktıları için insan etiketleri, model hakemi ve red team değerlendirmesi ayrıca gerekli.\n"
        f"- Bu testler tek başına gerçek/anonim veri gereksinimini karşılamaz.\n"
    )
    (reports/'eval_ozet_30.md').write_text(summary, encoding='utf-8')
    print(f"Değerlendirme: {passed}/{len(rows)} geçti (%{output['pass_rate']})")
    print(f"Adversarial: {output['adversarial_passed']}/{len(attacks)} geçti")
    for r in rows:
        print(f"{'✅' if r['passed'] else '❌'} {r['id']} {r['name']}")
    print('Raporlar:',reports)
    # Testte başarısız vaka olsa bile değerlendirme raporu üretildiği için 0 koduyla çık.
    # CI politika kontrolü ayrı adım olarak daha sonra eklenebilir.

if __name__ == '__main__':
    main()
