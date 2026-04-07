# HDLC 프레임 처리: 동기화, 프레임 추출, 비트 디스터핑, CRC 검증.
# AIS 신호는 HDLC 위에 올라타 있고 플래그는 항상 01111110 이다.

HDLC_FLAG = '01111110'


class FrameError(Exception):
    pass


def find_flag_positions(bits: str) -> list:
    # 1비트씩 밀면서 플래그 패턴을 찾는다.
    # SDR 캡처 특성상 비트열이 어느 위치에서 시작할지 모르기 때문에
    # 슬라이딩 방식으로 탐색하는 게 맞다.
    positions = []
    i = 0
    while i <= len(bits) - 8:
        if bits[i:i+8] == HDLC_FLAG:
            positions.append(i)
            i += 8  # 플래그 안에서 또 플래그를 찾는 일 없도록 건너뜀
        else:
            i += 1
    return positions


def extract_frames(bits: str) -> list:
    # 정상 케이스: 여는 플래그 ~ 닫는 플래그 사이를 프레임으로 추출.
    # SDR이 캡처를 중간에 끊으면 닫는 플래그가 잘릴 수 있어서
    # 마지막 플래그 이후 나머지도 일단 후보로 넣어둔다.
    # CRC 통과 여부로 실제 유효한 프레임인지 나중에 걸러진다.
    positions = find_flag_positions(bits)
    frames = []

    for i in range(len(positions) - 1):
        start = positions[i] + 8
        end = positions[i + 1]
        frame_bits = bits[start:end]
        if len(frame_bits) >= 24:  # 너무 짧으면 그냥 버림
            frames.append(frame_bits)

    # 닫는 플래그 없이 끝난 경우를 위한 fallback
    if positions:
        tail_start = positions[-1] + 8
        tail = bits[tail_start:]
        if len(tail) >= 24:
            frames.append(tail)

    return frames


def destuff(bits: str) -> str:
    # 송신 측에서 01111110 패턴이 데이터 안에 생기는 걸 막으려고
    # 1이 5개 연속되면 강제로 0을 하나 끼워넣는다.
    # 수신 측에서는 그걸 다시 빼줘야 한다.
    result = []
    one_count = 0
    i = 0
    while i < len(bits):
        bit = bits[i]
        if bit == '1':
            one_count += 1
            result.append('1')
            if one_count == 5:
                # 1이 5개 나왔으면 다음 비트는 삽입된 0이어야 함
                i += 1
                if i < len(bits):
                    if bits[i] == '0':
                        one_count = 0  # 삽입된 0 제거, 카운터 리셋
                    else:
                        raise FrameError("비트 스터핑 오류: 1이 5개 뒤에 0이 와야 함")
                one_count = 0
        else:
            one_count = 0
            result.append('0')
        i += 1
    return ''.join(result)


def check_crc(frame_bits: str) -> tuple:
    # CRC-16-CCITT, 반전 다항식 0x8408, 초기값 0xFFFF.
    # 데이터 + FCS 전체를 돌렸을 때 0xF0B8이 나오면 정상.
    # HDLC는 바이트 내 비트 순서가 LSB first라서 변환 시 주의해야 한다.
    if len(frame_bits) < 16:
        return frame_bits, False

    byte_count = len(frame_bits) // 8
    bytes_list = []
    for i in range(byte_count):
        byte_bits = frame_bits[i*8:(i+1)*8]
        val = int(byte_bits[::-1], 2)  # LSB first이므로 뒤집어서 정수 변환
        bytes_list.append(val)

    crc = 0xFFFF
    for byte in bytes_list:
        crc ^= byte
        for _ in range(8):
            if crc & 1:
                crc = (crc >> 1) ^ 0x8408
            else:
                crc >>= 1

    valid = (crc == 0xF0B8)
    data_bits = frame_bits[:byte_count * 8 - 16]  # 마지막 16비트는 FCS라 제거
    return data_bits, valid
