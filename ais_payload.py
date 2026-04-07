# AIS 페이로드에서 필드값을 뽑아내는 헬퍼들.
#
# 핵심 주의사항:
# 무선으로 보낼 때는 바이트 내 비트 순서가 LSB first다.
# ITU-R M.1371 문서의 필드 정의는 MSB first 기준이라
# 두 순서가 달라서 바이트마다 뒤집어줘야 한다.


def reorder_bits(data_bits: str) -> str:
    # 8비트씩 잘라서 각 바이트 내 비트 순서를 뒤집는다.
    # 이걸 안 하면 모든 필드값이 틀리게 나온다.
    result = []
    for i in range(0, len(data_bits), 8):
        byte_chunk = data_bits[i:i+8]
        result.append(byte_chunk[::-1])
    return ''.join(result)


def get_uint(bits: str, start: int, length: int) -> int:
    return int(bits[start:start+length], 2)


def get_int(bits: str, start: int, length: int) -> int:
    # 2의 보수 부호 처리
    val = get_uint(bits, start, length)
    if val >= (1 << (length - 1)):
        val -= (1 << length)
    return val


def sixbit_to_char(val: int) -> str:
    # AIS 6비트 문자 인코딩 (ITU-R M.1371-5 Table 47)
    # 0~31  -> ASCII 64~95  (@, A-Z 등)
    # 32~63 -> ASCII 32~63  (공백, !-? 등)
    if val < 32:
        return chr(val + 64)
    else:
        return chr(val)


def get_string(bits: str, start: int, length: int) -> str:
    # 6비트씩 잘라서 문자로 변환한다.
    # 빈 자리는 @ (값 0)으로 채워지므로 뒤의 @ 는 제거.
    chars = []
    for i in range(start, start + length, 6):
        sixbit = int(bits[i:i+6], 2)
        chars.append(sixbit_to_char(sixbit))
    return ''.join(chars).rstrip('@')


def get_bool(bits: str, start: int) -> bool:
    return bits[start] == '1'
