import sys
import random
import os
import pygame

# 초기화
pygame.init()
pygame.font.init()

WIDTH, HEIGHT = 980, 740
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Buckshot Roulette - Noir Terror Edition")
clock = pygame.time.Clock()

# 색상 정의 (흑백 느와르 컨셉트)
COLOR_BG = (12, 12, 12)
COLOR_WALL = (22, 22, 22)
COLOR_DESK = (25, 30, 27)
COLOR_DESK_SHADOW = (10, 12, 11)
COLOR_TEXT = (235, 235, 235)
COLOR_RED = (240, 30, 30)
COLOR_DARK_RED = (110, 10, 10)
COLOR_GREEN = (40, 210, 100)
COLOR_GRAY = (110, 110, 110)
COLOR_GOLD = (240, 200, 50)
COLOR_ITEM_BG = (35, 35, 40)

def get_korean_font(size, bold=False):
    font_path = "C:/Windows/Fonts/malgun.ttf"
    if not os.path.exists(font_path):
        font_path = "C:/Windows/Fonts/gulim.ttc"
    if os.path.exists(font_path):
        return pygame.font.Font(font_path, size)
    else:
        return pygame.font.SysFont("arial", size)

font_large = get_korean_font(21, bold=True)
font_medium = get_korean_font(15, bold=True)
font_small = get_korean_font(13, bold=True)

# 게임 상태 변수 (최대 체력 5로 설정)
round_num = 1
max_hp = 5
player_hp = 5
dealer_hp = 5
chamber = []
current_turn = "PLAYER"
log_message = "...어두운 방, 흑백의 테이블 위에 앉았습니다. 딜러가 침묵 속에 당신을 응시합니다."
winner = None
ai_timer = 0

# 연출 관련 변수
shotgun_aim = "IDLE"
target_aim_x, target_aim_y = 485, 401
current_aim_x, current_aim_y = 485, 401
anim_timer = 0
screen_shake = 0

is_loading_anim = False
loading_timer = 0

player_knife_active = False
dealer_knife_active = False

dynamic_splatters = []

player_skip_turn = False
dealer_skip_turn = False
player_items = []
dealer_items = []

blood_splatters = []
for _ in range(45):
    bx = random.randint(20, WIDTH - 20)
    by = random.randint(20, HEIGHT - 20)
    br = random.randint(12, 55)
    blood_splatters.append((bx, by, br))

def start_new_round():
    global round_num, player_hp, dealer_hp, max_hp, log_message
    round_num += 1
    if round_num > 3:
        round_num = 3
    max_hp = 5
    player_hp = max_hp
    dealer_hp = max_hp
    log_message = f"...라운드 {round_num} 진입. 흑백의 공기가 더욱 조여옵니다."
    reset_chamber()

def reset_chamber():
    global chamber, log_message, player_items, dealer_items, is_loading_anim, loading_timer, player_knife_active, dealer_knife_active
    live_count = random.randint(1, 3)
    blank_count = random.randint(1, 3)
    chamber = [True] * live_count + [False] * blank_count
    random.shuffle(chamber)
    
    is_loading_anim = True
    loading_timer = pygame.time.get_ticks()
    
    player_knife_active = False
    dealer_knife_active = False
    
    possible_items = ["magnifier", "cigarette", "beer", "handcuffs", "knife", "phone"]
    
    if round_num == 1 and len(player_items) == 0:
        player_items = [random.choice(possible_items) for _ in range(2)]
        dealer_items = [random.choice(possible_items) for _ in range(2)]
        log_message = f"쉘 장전 완료 (실탄 {live_count}발 / 공포탄 {blank_count}발). 순서는 감춰져 있습니다."
    else:
        if len(player_items) < 4:
            player_items.append(random.choice(possible_items))
        if len(dealer_items) < 4:
            dealer_items.append(random.choice(possible_items))
        log_message = f"새로운 쉘 재장전 완료 (실탄 {live_count}발 / 공포탄 {blank_count}발). 보급품 추가."

reset_chamber()

def trigger_screen_shake():
    global screen_shake
    screen_shake = 18

def add_dynamic_splash(is_player_hit):
    x = WIDTH // 2
    y = 520 if is_player_hit else 140
    for _ in range(25):
        angle = random.uniform(0, 6.28)
        speed = random.randint(4, 14)
        dx = speed * pygame.math.Vector2(1, 0).rotate_rad(angle).x
        dy = speed * pygame.math.Vector2(1, 0).rotate_rad(angle).y
        radius = random.randint(4, 13)
        dynamic_splatters.append([x, y, dx, dy, radius, 255])

def shoot(target_is_self):
    global player_hp, dealer_hp, current_turn, log_message, winner, shotgun_aim, anim_timer, chamber, player_skip_turn, dealer_skip_turn, player_knife_active, dealer_knife_active
    if not chamber or player_hp <= 0 or dealer_hp <= 0 or is_loading_anim:
        return

    if target_is_self:
        shotgun_aim = "SELF"
    else:
        shotgun_aim = "DEALER"
        
    anim_timer = pygame.time.get_ticks()
    is_live = chamber.pop(0)
    
    shooter = "당신" if current_turn == "PLAYER" else "딜러"
    active_knife = player_knife_active if current_turn == "PLAYER" else dealer_knife_active
    
    if current_turn == "PLAYER":
        player_knife_active = False
    else:
        dealer_knife_active = False

    damage = 2 if (is_live and active_knife) else (1 if is_live else 0)

    if is_live:
        trigger_screen_shake()
        
        if current_turn == "PLAYER":
            is_player_hit = True if target_is_self else False
        else:
            is_player_hit = False if target_is_self else True

        add_dynamic_splash(is_player_hit)
        
        if active_knife:
            log_message = f"💥 [격발] {shooter}이(가) 쏜 총은 [칼날이 강화된 실탄]이었습니다! (데미지 2배!)"
        else:
            log_message = f"💥 [격발] {shooter}이(가) 쏜 총은 [실탄]이었습니다!"
        
        if target_is_self:
            if current_turn == "PLAYER":
                player_hp -= damage
            else:
                dealer_hp -= damage
            current_turn = "DEALER" if current_turn == "PLAYER" else "PLAYER"
        else:
            if current_turn == "PLAYER":
                dealer_hp -= damage
            else:
                player_hp -= damage
            current_turn = "DEALER" if current_turn == "PLAYER" else "PLAYER"
    else:
        log_message = f"✨ [격발] {shooter}이(가) 쏜 총은 [공포탄]이었습니다."
        if active_knife:
            log_message += " (공포탄이라 칼 효과가 낭비되었습니다!)"
            
        if target_is_self:
            log_message += " (자신에게 공포탄: 턴 유지!)"
        else:
            log_message += " (상대에게 쏘았으므로 턴 교체)"
            current_turn = "DEALER" if current_turn == "PLAYER" else "PLAYER"

    if current_turn == "PLAYER" and player_skip_turn:
        player_skip_turn = False
        log_message += " [수갑] 당신의 손이 채워져 턴이 스킵됩니다!"
        current_turn = "DEALER"
    elif current_turn == "DEALER" and dealer_skip_turn:
        dealer_skip_turn = False
        log_message += " [수갑] 딜러의 손이 채워져 딜러의 턴이 스킵됩니다!"
        current_turn = "PLAYER"

    if player_hp <= 0:
        winner = "DEALER"
        current_turn = "GAME_OVER"
        log_message = "💀 플레이어 사망... 방 안의 불이 완전히 꺼집니다."
    elif dealer_hp <= 0:
        if round_num < 3:
            start_new_round()
        else:
            winner = "PLAYER"
            current_turn = "GAME_OVER"
            log_message = "🏆 딜러를 꺾고 승리했습니다! 거대한 현금 가방이 당신의 것입니다."
    elif not chamber:
        reset_chamber()

def use_item(item_index):
    global player_hp, log_message, chamber, player_items, dealer_skip_turn, player_knife_active
    if current_turn != "PLAYER" or item_index >= len(player_items) or is_loading_anim:
        return
    
    item_type = player_items.pop(item_index)
    
    if item_type == "magnifier":
        if chamber:
            bullet_type = "실탄" if chamber[0] else "공포탄"
            log_message = f"🔍 [확대경]: 총구를 살짝 열어 확인한 결과, 다음 탄은 [{bullet_type}]입니다."
    elif item_type == "cigarette":
        if player_hp < max_hp:
            player_hp += 1
            log_message = "🚬 [담배]: 연기를 깊게 들이마시며 체력을 회복합니다."
        else:
            log_message = "🚬 [담배]: 체력이 이미 가득 찼습니다."
    elif item_type == "beer":
        if chamber:
            discarded = chamber.pop(0)
            disc_str = "실탄" if discarded else "공포탄"
            log_message = f"🍺 [맥주]: 맥주캔을 따고 펌프질해 탄을 강제 배출했습니다 ({disc_str})."
            if not chamber:
                reset_chamber()
    elif item_type == "handcuffs":
        dealer_skip_turn = True
        log_message = "🔗 [수갑]: 철컥 소리와 함께 딜러의 손목을 테이블에 묶었습니다!"
    elif item_type == "knife":
        player_knife_active = True
        log_message = "🔪 [칼]: 총구에 칼을 장착했습니다! 다음 실탄 데미지가 2배가 됩니다."
    elif item_type == "phone":
        if len(chamber) >= 1:
            target_idx = random.randint(0, len(chamber) - 1)
            b_type = "실탄" if chamber[target_idx] else "공포탄"
            log_message = f"📱 [휴대폰]: 수화기 너머 목소리... '{target_idx + 1}번째 셸은 {b_type}이다.'"

def dealer_ai():
    global dealer_hp, dealer_items, log_message, chamber, current_turn, winner, player_hp, shotgun_aim, anim_timer, player_skip_turn, dealer_knife_active
    if not chamber or is_loading_anim:
        return
    
    if "knife" in dealer_items and not dealer_knife_active:
        dealer_items.remove("knife")
        dealer_knife_active = True
        log_message = "🔪 [딜러 행동]: 딜러가 총구에 칼을 장착했습니다! (다음 데미지 2배)"
        return
    elif "handcuffs" in dealer_items and not player_skip_turn:
        dealer_items.remove("handcuffs")
        player_skip_turn = True
        log_message = "🔗 [딜러 행동]: 딜러가 기괴한 미소를 지으며 당신에게 수갑을 채웠습니다!"
        return
    elif "cigarette" in dealer_items and dealer_hp < max_hp:
        dealer_items.remove("cigarette")
        dealer_hp += 1
        log_message = "🚬 [딜러 행동]: 딜러가 담배를 피우며 상처를 아물게 합니다."
        return
    elif "beer" in dealer_items and len(chamber) > 1:
        dealer_items.remove("beer")
        discarded = chamber.pop(0)
        disc_str = "실탄" if discarded else "공포탄"
        log_message = f"🍺 [딜러 행동]: 딜러가 맥주를 마시며 탄을 빼냈습니다 ({disc_str})."
        if not chamber:
            reset_chamber()
        return

    live_ratio = chamber.count(True) / len(chamber)
    if live_ratio <= 0.4:
        shoot(target_is_self=True)
    else:
        shoot(target_is_self=False)

# 버튼 영역 정의
btn_dealer = pygame.Rect(150, 640, 220, 50)
btn_self = pygame.Rect(390, 640, 220, 50)
btn_restart = pygame.Rect(390, 440, 200, 50)

item_btn_rects = [
    pygame.Rect(630, 640, 75, 50),
    pygame.Rect(715, 640, 75, 50),
    pygame.Rect(800, 640, 75, 50),
    pygame.Rect(885, 640, 75, 50)
]

running = True
while running:
    dt = clock.tick(30)
    ai_timer += dt

    if screen_shake > 0:
        screen_shake -= 1

    if shotgun_aim != "IDLE" and pygame.time.get_ticks() - anim_timer > 900:
        shotgun_aim = "IDLE"

    if shotgun_aim == "DEALER":
        target_aim_x, target_aim_y = 476, 240
    elif shotgun_aim == "SELF":
        target_aim_x, target_aim_y = 620, 406
    else:
        target_aim_x, target_aim_y = 485, 401

    current_aim_x += (target_aim_x - current_aim_x) * 0.08
    current_aim_y += (target_aim_y - current_aim_y) * 0.08

    if current_turn == "DEALER" and ai_timer > 1500 and not is_loading_anim:
        dealer_ai()
        ai_timer = 0

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            if current_turn == "PLAYER" and not is_loading_anim:
                if btn_dealer.collidepoint(pos):
                    shoot(False)
                    ai_timer = 0
                elif btn_self.collidepoint(pos):
                    shoot(True)
                    ai_timer = 0
                else:
                    for idx, rect in enumerate(item_btn_rects):
                        if rect.collidepoint(pos) and idx < len(player_items):
                            use_item(idx)
                            break
            if current_turn == "GAME_OVER" and btn_restart.collidepoint(pos):
                round_num = 1
                max_hp = 5
                player_hp = 5
                dealer_hp = 5
                player_items = []
                dealer_items = []
                winner = None
                current_turn = "PLAYER"
                shotgun_aim = "IDLE"
                reset_chamber()
        elif event.type == pygame.KEYDOWN and current_turn == "PLAYER" and not is_loading_anim:
            if event.key == pygame.K_RETURN:
                shoot(False)
                ai_timer = 0
            elif event.key == pygame.K_SPACE:
                shoot(True)
                ai_timer = 0

    shake_x = random.randint(-screen_shake, screen_shake) if screen_shake > 0 else 0
    shake_y = random.randint(-screen_shake, screen_shake) if screen_shake > 0 else 0

    screen.fill(COLOR_BG)

    # 1. 방 배경
    for bx in range(0, WIDTH, 70):
        pygame.draw.line(screen, COLOR_WALL, (bx + shake_x, 0), (bx + shake_x, 320), 1)
    for by in range(0, 320, 35):
        pygame.draw.line(screen, COLOR_WALL, (0, by + shake_y), (WIDTH, by + shake_y), 1)

    # 2. 딜러 연출
    if winner != "PLAYER":
        dx = WIDTH // 2 + shake_x + random.randint(-1, 1)
        dy = 105 + shake_y + random.randint(-1, 1)
        pygame.draw.circle(screen, (5, 5, 5), (dx, dy), 58)
        pygame.draw.circle(screen, (100, 100, 100), (dx, dy), 46)
        pygame.draw.ellipse(screen, (15, 15, 15), (dx - 26, dy - 18, 16, 22))
        pygame.draw.ellipse(screen, (15, 15, 15), (dx + 10, dy - 18, 16, 22))
        pygame.draw.circle(screen, (240, 20, 20), (dx - 18, dy - 7), 4)
        pygame.draw.circle(screen, (240, 20, 20), (dx + 18, dy - 7), 4)
        pygame.draw.arc(screen, (15, 15, 15), (dx - 22, dy - 1, 44, 28), 3.14, 0, 6)
    else:
        disappear_txt = font_medium.render("[딜러는 쓰러졌고, 거대한 현금 가방이 남겨졌습니다]", True, COLOR_GOLD)
        screen.blit(disappear_txt, (WIDTH // 2 - disappear_txt.get_width() // 2 + shake_x, 90 + shake_y))

    # 라운드 및 체력 표시
    round_txt = font_medium.render(f"=== [ ROUND {round_num} ] ===", True, COLOR_GOLD)
    screen.blit(round_txt, (WIDTH // 2 - round_txt.get_width() // 2 + shake_x, 20 + shake_y))

    dealer_status = f"DEALER HP: {'[♥] ' * dealer_hp}" + (" [수갑속박]" if dealer_skip_turn else "") + (" [🔪칼장착]" if dealer_knife_active else "")
    dealer_txt = font_large.render(dealer_status, True, COLOR_RED)
    screen.blit(dealer_txt, (50 + shake_x, 155 + shake_y))

    player_status = f"PLAYER HP: {'[♥] ' * player_hp}" + (" [수갑속박]" if player_skip_turn else "") + (" [🔪칼장착]" if player_knife_active else "")
    player_txt = font_large.render(player_status, True, COLOR_TEXT)
    screen.blit(player_txt, (530 + shake_x, 155 + shake_y))

    # 3. 게임 테이블
    desk_rect = pygame.Rect(60 + shake_x, 215 + shake_y, 860, 365)
    pygame.draw.rect(screen, COLOR_DESK_SHADOW, desk_rect, border_radius=14)
    inner_desk_rect = pygame.Rect(65 + shake_x, 220 + shake_y, 850, 355)
    pygame.draw.rect(screen, (35, 40, 38), inner_desk_rect, border_radius=12)
    
    pygame.draw.ellipse(screen, (60, 70, 65), (240 + shake_x, 245 + shake_y, 500, 230), width=2)
    
    paper_rect = pygame.Rect(435 + shake_x, 335 + shake_y, 110, 70)
    pygame.draw.rect(screen, (200, 200, 200), paper_rect, border_radius=3)
    doc_title = font_small.render("LIABILITY", True, (20, 20, 20))
    screen.blit(doc_title, (paper_rect.x + 22, paper_rect.y + 26))

    if current_turn == "GAME_OVER" and winner == "PLAYER":
        bag_rect = pygame.Rect(WIDTH // 2 - 90 + shake_x, 310 + shake_y, 180, 110)
        pygame.draw.rect(screen, (55, 38, 25), bag_rect, border_radius=8)
        pygame.draw.rect(screen, (35, 22, 12), bag_rect, width=3, border_radius=8)
        pygame.draw.rect(screen, COLOR_GOLD, (WIDTH // 2 - 20 + shake_x, 320 + shake_y, 40, 16), border_radius=3)
        bag_label = font_medium.render("[$ CASH BAG $]", True, COLOR_GOLD)
        screen.blit(bag_label, (WIDTH // 2 - bag_label.get_width() // 2 + shake_x, 355 + shake_y))

    for sy in range(220 + shake_y, 220 + shake_y + 355, 8):
        pygame.draw.line(screen, (0, 0, 0, 25), (65 + shake_x, sy), (915 + shake_x, sy), 1)

    # 4. 하단 대사 자막 바
    sub_bg = pygame.Rect(90 + shake_x, 550 + shake_y, 800, 48)
    pygame.draw.rect(screen, (15, 15, 15), sub_bg, border_radius=6)
    pygame.draw.rect(screen, (80, 80, 80), sub_bg, width=2, border_radius=6)
    msg_surface = font_medium.render(log_message, True, COLOR_TEXT)
    screen.blit(msg_surface, msg_surface.get_rect(center=sub_bg.center))

    # 5. 샷건 연출
    if current_turn != "GAME_OVER" and not is_loading_anim:
        bx, by = int(current_aim_x), int(current_aim_y)
        if shotgun_aim == "DEALER":
            pygame.draw.rect(screen, (70, 70, 75), (bx - 8, by - 100, 18, 150), border_radius=3)
            pygame.draw.rect(screen, (120, 120, 130), (bx - 5, by - 100, 5, 150))
            pygame.draw.rect(screen, (220, 30, 30), (bx - 2, by - 104, 4, 6))
            aim_notice = font_small.render("🎯 총구가 딜러를 향했습니다!", True, COLOR_RED)
            screen.blit(aim_notice, (WIDTH // 2 - aim_notice.get_width() // 2 + shake_x, 195 + shake_y))
        elif shotgun_aim == "SELF":
            pygame.draw.rect(screen, (70, 70, 75), (bx - 80, by, 160, 18), border_radius=3)
            pygame.draw.rect(screen, (120, 120, 130), (bx - 80, by + 3, 160, 5))
            pygame.draw.rect(screen, (220, 30, 30), (bx - 84, by + 7, 6, 4))
            aim_notice = font_small.render("🎯 총구가 자신을 향했습니다!", True, (180, 200, 220))
            screen.blit(aim_notice, (WIDTH // 2 - aim_notice.get_width() // 2 + shake_x, 195 + shake_y))
        else:
            base_x, base_y = 370 + shake_x, 405 + shake_y
            pygame.draw.rect(screen, (60, 45, 35), (base_x, base_y - 3, 90, 22), border_radius=5)
            pygame.draw.rect(screen, (50, 50, 55), (base_x + 90, base_y - 5, 40, 26), border_radius=2)
            pygame.draw.rect(screen, (80, 80, 90), (base_x + 130, base_y - 4, 160, 20), border_radius=3)
            pygame.draw.rect(screen, (60, 45, 35), (base_x + 180, base_y - 6, 50, 24), border_radius=4)

    # 장전 모션
    if is_loading_anim:
        elapsed = pygame.time.get_ticks() - loading_timer
        if elapsed < 1800:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 210))
            screen.blit(overlay, (0, 0))
            
            load_title = font_large.render("=== [ 딜러가 셸을 장전하고 섞는 중 ] ===", True, COLOR_GOLD)
            screen.blit(load_title, (WIDTH // 2 - load_title.get_width() // 2, 270))
            
            chamber_box = pygame.Rect(WIDTH // 2 - 180, 335, 360, 80)
            pygame.draw.rect(screen, (20, 20, 20), chamber_box, border_radius=8)
            pygame.draw.rect(screen, COLOR_GOLD, chamber_box, width=2, border_radius=8)
            
            total_bullets = len(chamber)
            for idx in range(total_bullets):
                bx_pos = WIDTH // 2 - 140 + (idx * (280 // max(1, total_bullets - 1) if total_bullets > 1 else 0))
                if total_bullets == 1:
                    bx_pos = WIDTH // 2
                
                pygame.draw.circle(screen, (130, 130, 135), (bx_pos, 375), 20)
                pygame.draw.circle(screen, (190, 190, 195), (bx_pos, 375), 20, 2)
            
            live_c = chamber.count(True)
            blank_c = chamber.count(False)
            info_text = font_medium.render(f"실탄 {live_c}발과 공포탄 {blank_c}발이 무작위로 섞였습니다.", True, COLOR_TEXT)
            screen.blit(info_text, (WIDTH // 2 - info_text.get_width() // 2, 440))
        else:
            is_loading_anim = False

    ammo_str = f">> 탄창 상태 — 남은 총알: {len(chamber)}발 (실탄: {chamber.count(True)} / 공포탄: {chamber.count(False)})"
    ammo_txt = font_medium.render(ammo_str, True, COLOR_GOLD)
    screen.blit(ammo_txt, (90 + shake_x, 225 + shake_y))

    # 6. 동적 피 튀김 파티클 업데이트 및 렌더링
    for p in dynamic_splatters[:]:
        p[0] += p[2]
        p[1] += p[3]
        p[3] += 0.5
        p[5] -= 8
        if p[5] <= 0:
            dynamic_splatters.remove(p)
        else:
            surf = pygame.Surface((p[4]*2, p[4]*2), pygame.SRCALPHA)
            pygame.draw.circle(surf, (230, 20, 20, max(0, p[5])), (p[4], p[4]), p[4])
            screen.blit(surf, (int(p[0]-p[4]), int(p[1]-p[4])))

    if current_turn == "GAME_OVER" and winner == "DEALER":
        for bx, by, br in blood_splatters:
            pygame.draw.circle(screen, COLOR_DARK_RED, (bx, by), br)
            pygame.draw.circle(screen, COLOR_RED, (bx + 4, by + 4), br // 2)

    # 7. 하단 조작 버튼 및 아이템창
    if current_turn != "GAME_OVER" and not is_loading_anim:
        turn_str = "당신의 턴입니다. 행동을 선택하세요." if current_turn == "PLAYER" else "딜러가 음산하게 고민 중입니다..."
        turn_txt = font_medium.render(turn_str, True, COLOR_GOLD)
        screen.blit(turn_txt, (WIDTH // 2 - turn_txt.get_width() // 2, 610))

        c1 = (220, 45, 45) if current_turn == "PLAYER" else COLOR_GRAY
        pygame.draw.rect(screen, c1, btn_dealer, border_radius=6)
        t1 = font_medium.render("상대(딜러) 사격 [Enter]", True, COLOR_TEXT)
        screen.blit(t1, t1.get_rect(center=btn_dealer.center))

        c2 = (60, 110, 160) if current_turn == "PLAYER" else COLOR_GRAY
        pygame.draw.rect(screen, c2, btn_self, border_radius=6)
        t2 = font_medium.render("자신 사격 [Space]", True, COLOR_TEXT)
        screen.blit(t2, t2.get_rect(center=btn_self.center))

        item_names = {
            "magnifier": "확대경", 
            "cigarette": "담배", 
            "beer": "맥주", 
            "handcuffs": "수갑",
            "knife": "칼",
            "phone": "휴대폰"
        }
        for i, rect in enumerate(item_btn_rects):
            pygame.draw.rect(screen, COLOR_ITEM_BG, rect, border_radius=6)
            pygame.draw.rect(screen, COLOR_GOLD, rect, width=2, border_radius=6)
            if i < len(player_items):
                item_label = item_names.get(player_items[i], "아이템")
                it_txt = font_small.render(f"[{item_label}]", True, COLOR_GOLD)
            else:
                it_txt = font_small.render("(-)", True, COLOR_GRAY)
            screen.blit(it_txt, it_txt.get_rect(center=rect.center))
    elif current_turn == "GAME_OVER":
        pygame.draw.rect(screen, COLOR_GOLD, btn_restart, border_radius=6)
        re_txt = font_medium.render("다시 시작", True, (20, 20, 20))
        screen.blit(re_txt, re_txt.get_rect(center=btn_restart.center))

    pygame.display.flip()

pygame.quit()
sys.exit()