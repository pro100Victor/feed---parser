import json
import csv
from typing import List, Dict, Any
from datetime import datetime


def write_valid_offers(offers: List[Dict[str, Any]], output_dir: str = 'output', base_name: str = ''):
    """Сохраняет валидные предложения в JSON
    output_dir - папка для сохранения"""
    import os
    os.makedirs(output_dir, exist_ok=True)

    if base_name:
        file_path = f"{output_dir}/valid_offers_{base_name}.json"
    else:
        file_path = f"{output_dir}/valid_offers.json"

    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(offers, f, ensure_ascii=False, indent=2)

    print(f"Валидные записи сохранены: {file_path}")


def write_rejected_offers(rejected: List[Dict[str, Any]], output_dir: str = 'output', base_name: str = ''):
    """Сохраняет отклоненные предложения в CSV"""
    import os
    os.makedirs(output_dir, exist_ok=True)

    if base_name:
        file_path = f"{output_dir}/rejected_offers_{base_name}.csv"
    else:
        file_path = f"{output_dir}/rejected_offers.csv"

    with open(file_path, 'w', encoding='utf-8', newline='') as f:
        if rejected:
            fieldnames = list(rejected[0].keys())
            writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter=';')
            writer.writeheader()
            writer.writerows(rejected)
        else:
            writer = csv.writer(f, delimiter=';')
            writer.writerow(['message'])
            writer.writerow(['Все записи валидны'])

    print(f"Отклоненные записи сохранены: {file_path}")


def write_summary(
        file_id: str,
        total_read: int,
        valid_count: int,
        rejected_count: int,
        duplicate_count: int,
        sources: Dict[str, int],
        output_dir: str = 'output',
        base_name: str = ''
):
    """Сохраняет краткий итог в JSON"""
    import os
    os.makedirs(output_dir, exist_ok=True)

    if base_name:
        file_path = f"{output_dir}/summary_{base_name}.json"
    else:
        file_path = f"{output_dir}/summary.json"

    summary = {"file_id": file_id,
               "timestamp": datetime.now().isoformat(),
               "total_read": total_read,
               "valid_count": valid_count,
               "rejected_count": rejected_count,
               "duplicate_count": duplicate_count,
               "sources": sources,
               "summary": {
                   "success_rate": f"{(valid_count / total_read * 100):.1f}%" if total_read > 0 else "0%",
                   "status": "OK" if valid_count == total_read else "Есть ошибки"
               }
    }

    file_path = f"{output_dir}/summary.json"

    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    print(f"Итоговый отчет: {file_path}")
    print("\n" + "=" * 50)
    print(f"ИТОГ:")
    print(f"Всего прочитано: {total_read}")
    print(f"Валидных: {valid_count}")
    print(f"Отклонено: {rejected_count}")
    print(f"Дубликатов: {duplicate_count}")
    print(f"Успешность: {summary['summary']['success_rate']}")
    print("=" * 50)