from PIL import Image, ImageDraw
import os
import sys

def create_circular_mask(size):
    """원형 마스크 생성"""
    mask = Image.new('L', size, 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse((0, 0) + size, fill=255)
    return mask

def crop_gif_to_circle(input_path, output_path, background='white'):
    """GIF를 원형으로 자르기"""
    try:
        # GIF 열기
        gif = Image.open(input_path)
        
        # 프레임들을 저장할 리스트
        frames = []
        
        # GIF의 모든 프레임 처리
        try:
            while True:
                # 현재 프레임을 RGB로 변환 (알파 채널 제거)
                frame = gif.convert("RGB")
                
                # 정사각형으로 만들기 (원형 크롭을 위해)
                width, height = frame.size
                size = min(width, height)
                
                # 중앙 기준으로 정사각형 크롭
                left = (width - size) // 2
                top = (height - size) // 2
                right = left + size
                bottom = top + size
                frame = frame.crop((left, top, right, bottom))
                
                # 원형 마스크 생성
                mask = create_circular_mask((size, size))
                
                # 배경색 설정 (기본: 흰색)
                if background == 'white':
                    bg_color = (255, 255, 255)
                elif background == 'black':
                    bg_color = (0, 0, 0)
                elif background == 'transparent':
                    # 투명 배경을 위해 RGBA 사용
                    output = Image.new('RGBA', (size, size), (0, 0, 0, 0))
                    frame = frame.convert("RGBA")
                    output.paste(frame, (0, 0))
                    output.putalpha(mask)
                    frames.append(output)
                    gif.seek(gif.tell() + 1)
                    continue
                else:
                    bg_color = (255, 255, 255)  # 기본값
                
                # 배경이 있는 이미지 생성
                output = Image.new('RGB', (size, size), bg_color)
                
                # 원형 마스크를 사용해서 이미지 합성
                output.paste(frame, (0, 0), mask)
                
                # 프레임 저장
                frames.append(output)
                
                # 다음 프레임으로 이동
                gif.seek(gif.tell() + 1)
                
        except EOFError:
            pass  # 모든 프레임 처리 완료
        
        # GIF 정보 가져오기
        duration = gif.info.get('duration', 100)  # 프레임 간격 (밀리초)
        loop = gif.info.get('loop', 0)  # 반복 횟수
        
        # 새로운 GIF로 저장
        if frames:
            frames[0].save(
                output_path,
                save_all=True,
                append_images=frames[1:],
                duration=duration,
                loop=loop,
                disposal=2,  # 각 프레임을 완전히 대체
                transparency=0
            )
            print(f"✅ 성공적으로 저장됨: {output_path}")
            print(f"   - 프레임 수: {len(frames)}")
            print(f"   - 크기: {frames[0].size}")
        else:
            print("❌ 처리할 프레임이 없습니다.")
            
    except Exception as e:
        print(f"❌ 오류 발생: {str(e)}")

def main():
    # 명령행 인자 확인
    if len(sys.argv) < 2:
        print("사용법: python circular_gif.py <input.gif> [output.gif] [background]")
        print("예시: python circular_gif.py my_animation.gif circular_animation.gif white")
        print("배경 옵션: white (기본값), black, transparent")
        sys.exit(1)
    
    input_file = sys.argv[1]
    
    # 출력 파일명 설정
    if len(sys.argv) >= 3 and not sys.argv[2] in ['white', 'black', 'transparent']:
        output_file = sys.argv[2]
        background = sys.argv[3] if len(sys.argv) >= 4 else 'white'
    else:
        # 입력 파일명에 '_circular' 추가
        base, ext = os.path.splitext(input_file)
        output_file = f"{base}_circular{ext}"
        background = sys.argv[2] if len(sys.argv) >= 3 else 'white'
    
    # 입력 파일 확인
    if not os.path.exists(input_file):
        print(f"❌ 파일을 찾을 수 없습니다: {input_file}")
        sys.exit(1)
    
    # GIF 처리
    print(f"🔄 처리 중: {input_file}")
    print(f"📋 배경: {background}")
    crop_gif_to_circle(input_file, output_file, background)

if __name__ == "__main__":
    main()