# 스프라이트 만들기 (32비트)

예전 스프라이트 단계의 기록 (지금 게임 그림은 `stairs_agents` Designer와 `data/approved/files`).

1~4. (지움, 2026-12-03) 16비트 원본 `src16/` · `fix_arms.py` · `upgrade32.py` 단계는 지금 게임에서 쓰지 않아 지웠다 — git 기록에 있다.
   지금 게임 그림은 Designer(`python -m stairs_agents designer --art pixellab`)와 사람이 승인해 얼린 `data/approved/files`가 만든다.
5. `python tools/sprites/pixellab_people.py build` — 사람 시트(`player` 5직급 · `rival` · `staff` 4명)를 PixelLab 그림으로 바꾼다.
   - PixelLab에서 사무직 사원 한 사람(옆모습 · 앞모습)을 만들고 게임 동작 17개를 만들어 `pixellab/`에 저장했다 (`char`, `anims` 단계, 토큰 `PIXELLAB_API_TOKEN`). `build`는 저장된 것만 써서 토큰이 없어도 된다
   - 칸 배치는 그대로(`sprite_definition.json`을 바꾸지 않음). 칸마다 발 줄·몸 가운데와 줄마다 정장 색은 바꾸기 전 시트 `pixellab/_reference/`를 따른다
   - 막기는 한 팔만(두 팔을 벌린 자세는 몸 가운데에서 팔 내린 첫 프레임과 이어 붙임), 오른쪽은 왼쪽을 뒤집고, 막기 성공은 손이 번쩍 → 몸이 밀림. 칸보다 넓은 팔은 몸 밖만 가로로 좁힌다
   - 민얼굴: 사람(주인공·경쟁 사원·로비 직원)은 모두 민얼굴 캐릭터(`CHAR_FACELESS`, 눈·코·입·귀 없음)에서 만든 동작으로 그리고 `people_faces.json`의 faceless에 적는다 (Sprite QA가 확인)
   - 주인공의 막기는 과장되게(`parry_*_x`: 넓은 자세, 몸 기울임, 한 팔을 멀리), 막기 성공 2는 6px 밀림. 칸보다 넓은 팔·다리는 허리 폭 밖만 가로로 좁힌다
   - `pixellab_sheets.json`에 PixelLab 시트를 적는다 (애니메이션 QA가 그림의 안쪽 선을 '몸을 가르는 외곽선'으로 세지 않게)
   - 한 단계 거칠게(`crunch`): 그림 픽셀 = 시트 2x2 (칸마다 가장 많은 색, 같은 수면 피부 > 안쪽은 밝은 쪽 > 가장자리는 어두운 쪽), 줄마다 48색
   - 막기 중간은 한 팔로 밀치는 자세(`attack`), 반쪽을 이어 붙이지 않는다 (이어 붙이면 그림이 칸에서 잘려 보였다)
6. `python tools/sprites/pixellab_obstacles.py build` — 장애물(`projectiles` · `obstacles` · `sticky`)을 PixelLab 그림으로. 물건마다 게임 해상도(32px)로 바로 그리고 둘째 모습은 그 그림에서 시작해 그린다(init_image), 48 프레임은 PixelLab `/resize`로 24px로 줄여 2배. 결과는 `pixellab/` (`gen` 단계에서 만듦)
7. `python tools/qa/run_all.py --fast` — 스프라이트·애니메이션·해부학 QA
