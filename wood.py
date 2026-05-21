import math
from collections import defaultdict


def calculate_frame(L, H):
    """Возвращает словарь {название/длина: количество} для одной рамы. L и H в см."""
    pieces = defaultdict(int)

    if L == 300:
        pieces['300'] += 2
        if H <= 300:
            pieces[str(int(H - 8))] += 3
            pieces['144'] += 2
        else:
            i = (H % 300) - 8
            pieces['300 (высота)'] += 3
            pieces['соединялки'] += 3
            pieces[f'{int(i)} (высота)'] += 3
            if H > 330:
                pieces['144'] += 4
            else:
                pieces['144'] += 2
        pieces['укосины'] += 4

    elif L < 300:
        pieces[str(int(L))] += 2
        R = (L - 12) / 2
        if H <= 300:
            pieces[str(int(H - 8))] += 3
            pieces[str(int((L - 12) / 2))] += 2
        else:
            i = (H % 300) - 8
            pieces['300 (высота)'] += 3
            pieces['соединялки (высота)'] += 3
            pieces[f'{int(i)} (высота)'] += 3
            if H > 330:
                pieces[f'{int(R)} (распорки)'] += 4
            else:
                pieces[f'{int(R)} (распорки)'] += 2
        pieces['укосины'] += 4

    else:  # L > 300
        cou = int((L // 300) * 2)
        dop = L % 300
        pieces['300'] += cou
        pieces[str(int(dop))] += 2
        if H <= 300:
            h = int(math.ceil(L / 150) + 1)
            pieces[str(int(H - 8))] += h
            q = h - 4
            pieces['150'] += q
            pieces['укосины'] += 4
            pieces['соединялки'] += cou
        else:
            h = int(math.ceil(L / 150) + 1)
            p = int((H % 300) - 8)
            pieces['300'] += h
            pieces[str(p)] += h
            pieces['соединялки'] += h + cou

    return pieces


def print_pieces(pieces, quantity=1):
    for name, count in pieces.items():
        print(f"  {name} — {count * quantity} шт")


def main():
    totals = defaultdict(int)
    frames = []

    print("Введите рамы. Для завершения введите 'стоп'.\n")

    frame_num = 1
    while True:
        print(f"--- Рама {frame_num} ---")
        l_raw = input("Длина в метрах (или 'стоп'): ").strip().replace(',', '.')
        if l_raw.lower() in ('стоп', 'stop', 'q'):
            break

        h_raw = input("Высота в метрах: ").strip().replace(',', '.')
        n_raw = input("Количество таких рам: ").strip()

        L = float(l_raw) * 100
        H = float(h_raw) * 100
        N = int(n_raw)

        pieces = calculate_frame(L, H)

        print(f"\nРама {frame_num} ({l_raw} × {h_raw} м) × {N} шт:")
        print_pieces(pieces, N)
        print()

        for name, count in pieces.items():
            totals[name] += count * N

        frames.append((l_raw, h_raw, N))
        frame_num += 1

    if not frames:
        return

    print("\n" + "=" * 35)
    print("ИТОГО ПО ВСЕМ РАМАМ:")
    print("=" * 35)
    for name, count in totals.items():
        print(f"  {name} — {count} шт")


if __name__ == '__main__':
    main()
