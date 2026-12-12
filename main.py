# -*- coding: utf-8 -*-
"""기록 CSV 를 읽어 분류별로 묶어 보는 프로그램.

실행
    python3 main.py

주의
    이 코드는 어딘가 고장나 있습니다. 어디가 왜 고장났는지 찾는 것이
    13주차의 첫 번째 일입니다. 고치기 전에 「명세」부터 복원하세요.
"""
import csv
import sys
import config


def 읽기(경로):
    """CSV 파일을 읽고, 읽기 오류는 숨기지 않는다."""
    with open(경로, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def 정제(행들, 설정):
    """유효한 기록을 남기고 날짜·분류·금액이 같은 중복은 제외한다."""
    남김 = []
    확인한_기록 = set()
    버림 = {
        "수치가 비어 있음": 0,
        "숫자가 아님": 0,
        "범위 밖": 0,
        "중복": 0,
    }

    for 행 in 행들:
        날짜 = 행[설정["날짜열"]]
        분류 = 행[설정["분류열"]]
        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            값 = int(원값)
        except ValueError:
            버림["숫자가 아님"] += 1
            continue

        if 값 < 0 or 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        기록 = (날짜, 분류, 값)

        if 기록 in 확인한_기록:
            버림["중복"] += 1
            continue

        확인한_기록.add(기록)
        남김.append(기록)

    return 남김, 버림


def 찾기(남김, 분류명):
    """입력한 분류명과 정확히 같은 기록만 반환한다."""
    return [
        기록 for 기록 in 남김
        if 기록[1] == 분류명
    ]


def 묶기(남김):
    """분류별 합계·건수·최댓값을 한 번에 구한다."""
    결과 = {}

    for 날짜, 분류, 값 in 남김:
        if 분류 not in 결과:
            결과[분류] = [0, 0, 값]

        결과[분류][0] += 값
        결과[분류][1] += 1

        if 값 > 결과[분류][2]:
            결과[분류][2] = 값

    return 결과


def 표_찍기(제목, 표, 단위):
    """분류별 수치를 큰 값부터 출력한다."""
    print()
    print("[%s]" % 제목)

    for 분류 in sorted(표, key=lambda k: -표[k]):
        print("  %-12s %10s %s" % (
            분류, format(표[분류], ","), 단위
        ))


def 분석하고_출력하기(남김, 설정):
    """분류별 합계·건수·최댓값과 전체 평균을 출력한다."""
    단위 = 설정["단위"]
    묶음 = 묶기(남김)

    표_찍기("분류별 합계", {k: v[0] for k, v in 묶음.items()}, 단위)
    표_찍기("분류별 건수", {k: v[1] for k, v in 묶음.items()}, "건")
    표_찍기("분류별 최댓값", {k: v[2] for k, v in 묶음.items()}, 단위)

    print()
    if len(남김) > 0:
        전체합 = 0
        for 날짜, 분류, 값 in 남김:
            전체합 += 값

        print("전체 평균: %.1f %s" % (
            전체합 / len(남김), 단위
        ))
    else:
        print("전체 평균: 분석할 행이 없습니다")


def 내보내기(묶음, 경로="결과.csv"):
    """분류별 합계를 CSV 파일로 저장한다."""
    with open(경로, "w", encoding="utf-8-sig", newline="") as f:
        쓰기 = csv.writer(f)
        쓰기.writerow(["분류", "합계"])

        for 분류 in sorted(묶음, key=lambda k: -묶음[k][0]):
            쓰기.writerow([분류, 묶음[분류][0]])


def main():
    if len(sys.argv) >= 2:
        이름 = sys.argv[1]
        설정 = config.DOMAINS[이름]
    else:
        설정 = config.설정()

    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 설정)
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())
    ))

    if len(sys.argv) >= 3:
        분류명 = sys.argv[2].strip()
        대상 = 찾기(남김, 분류명)
        print("검색한 분류: %s" % 분류명)
        print("검색 결과: %d건" % len(대상))

        if not 대상:
            print("해당 분류의 기록이 없습니다.")
            print("CSV를 저장하지 않았습니다.")
            return
    else:
        대상 = 남김

    분석하고_출력하기(대상, 설정)
    내보내기(묶기(대상))
    print("CSV 저장 완료: 결과.csv")


if __name__ == "__main__":
    main()