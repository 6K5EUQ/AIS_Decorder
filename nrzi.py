# AIS는 HDLC 기반이라 NRZI-S 방식을 쓴다.
# 전이(transition)가 0, 무전이가 1 — 반대로 헷갈리기 쉬우니 주의.


def nrzi_decode(bits: str, initial: str = '0') -> str:
    # initial은 첫 비트 이전의 가상 상태값.
    # 어차피 프리앰블 구간에서 흡수되므로 0이든 1이든 결과에 큰 차이 없음.
    # 그래도 확실히 하려면 0, 1 둘 다 시도하고 플래그 검출되는 쪽을 쓰면 된다.
    if not bits:
        return ''
    previous = initial
    decoded = []
    for b in bits:
        if b == previous:
            decoded.append('1')  # 같으면 무전이 -> 1
        else:
            decoded.append('0')  # 달라졌으면 전이 -> 0
        previous = b
    return ''.join(decoded)
