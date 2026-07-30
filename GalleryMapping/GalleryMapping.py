import cv2
import numpy as np

# 배경 이미지 로드
gallery_img = cv2.imread('gallery.png')
if gallery_img is None:
    print("Error: Cannot find 'gallery.png'")
    exit()

# 합성할 3개의 이미지 파일 리스트 생성
art_files = ['art_1.jpg', 'art_2.jpg', 'art_3.jpg']
art_images = []

for file in art_files:
    img = cv2.imread(file)
    if img is not None:
        art_images.append(img)
    else:
        # 이미지가 없을 경우를 대비한 대체 컬러 이미지 생성
        fallback = np.zeros((400, 400, 3), dtype=np.uint8)
        fallback[:] = (np.random.randint(0, 255), np.random.randint(0, 255), np.random.randint(0, 255))
        art_images.append(fallback)

# 현재 어떤 그림을 넣을지 가리키는 인덱스 (0 -> 1 -> 2)
current_art_idx = 0

click_pts = []
display_img = gallery_img.copy()

def mouse_callback(event, x, y, flags, param):
    global click_pts, display_img, current_art_idx
    
    # 3개 그림을 모두 매핑했다면 클릭 이벤트 종료
    if current_art_idx >= len(art_images):
        return
        
    if event == cv2.EVENT_LBUTTONDOWN:
        if len(click_pts) < 4:
            click_pts.append([x, y])
            # 클릭한 지점에 파란색 점과 현재 번호 표시 (구분을 위해 파란색으로 변경)
            cv2.circle(display_img, (x, y), 5, (255, 0, 0), -1)
            cv2.putText(display_img, str(len(click_pts)), (x + 10, y + 10), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)
            cv2.imshow('Media Art Projector Simulator', display_img)
            
        if len(click_pts) == 4:
            # 현재 넣을 차례인 그림 선택
            current_art = art_images[current_art_idx]
            h, w = current_art.shape[:2]
            
            # 우상 -> 좌상 -> 좌하 -> 우하에 매칭
            # 원본 이미지의 좌표 배열을 똑같은 순서로 맞춰 설정
            src_pts = np.float32([[w, 0], [0, 0], [0, h], [w, h]])
            
            dst_pts = np.float32(click_pts)
            matrix = cv2.getPerspectiveTransform(src_pts, dst_pts)
            
            gh, gw = gallery_img.shape[:2]
            warped_art = cv2.warpPerspective(current_art, matrix, (gw, gh))
            
            mask = np.zeros((gh, gw), dtype=np.uint8)
            cv2.fillConvexPoly(mask, np.int32(dst_pts), 255)
            mask_inv = cv2.bitwise_not(mask)
            
            # 기존 화면(이미 그림이 채워져 있을 수 있음)에서 현재 액자 자리를 파냄
            bg_masked = cv2.bitwise_and(display_img, display_img, mask=mask_inv)
            result = cv2.add(bg_masked, warped_art)
            
            # 다음 턴을 위해 화면 업데이트 및 좌표 리스트 초기화
            display_img = result
            click_pts = []
            current_art_idx += 1  # 다음 그림 인덱스로 증가
            
            cv2.imshow('Media Art Projector Simulator', display_img)
            
            if current_art_idx < len(art_images):
                print(f"[{current_art_idx + 1}번째 그림 준비 완료] 다음 액자의 4개 모서리를 클릭하세요.")
            else:
                print("모든 미디어아트 작품 전시 완료! 'R'을 누르면 처음부터 다시 시작합니다.")

cv2.namedWindow('Media Art Projector Simulator')
cv2.setMouseCallback('Media Art Projector Simulator', mouse_callback)

print("[1번째 그림 매핑 시작]")
print("오른쪽 위 -> 왼쪽 위 -> 왼쪽 아래 -> 오른쪽 아래 순서로 액자 모서리를 클릭하세요.")

while True:
    cv2.imshow('Media Art Projector Simulator', display_img)
    key = cv2.waitKey(1) & 0xFF
    
    # 'r' 누르면 모든 액자 초기화 및 첫 번째 그림부터 재시작
    if key == ord('r') or key == ord('R'):
        click_pts = []
        current_art_idx = 0
        display_img = gallery_img.copy()
        print("\n초기화 되었습니다. 1번째 그림부터 다시 시작합니다.")
    elif key == 27:
        break

cv2.destroyAllWindows()