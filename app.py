import streamlit as st
import json
import os
import datetime

# ==========================================
# 1. 초기 설정
# ==========================================
st.set_page_config(page_title="K-조별과제 빌런 테스트", page_icon="🎓")

st.title("🎓 K-조별과제 빌런 테스트")
st.info("🎓 **제출자 정보** | 학번: 2023204040 / 이름: 윤태영")
st.markdown("---")

# ==========================================
# 2. 데이터 로드
# ==========================================
@st.cache_data
def load_data():
    base_path = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(base_path, 'data.json')
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)

try:
    result_data = load_data()
except FileNotFoundError:
    st.error("에러: 'data.json' 파일을 찾을 수 없습니다.")
    st.stop()

# ==========================================
# 3. 세션 상태 초기화
# ==========================================
if "step" not in st.session_state: st.session_state.step = "login" 
if "q_idx" not in st.session_state: st.session_state.q_idx = 0
if "answers" not in st.session_state: st.session_state.answers = {} 
if "users" not in st.session_state: st.session_state.users = {"kw": "1234"}
if "logged_in" not in st.session_state: st.session_state.logged_in = False

# ==========================================
# 4. 시간순 스토리라인 질문 세팅 (블라인드 매핑)
# ==========================================
questions = [
    {"q": "1. [조 편성] 대망의 팀플 시작. 편성된 조대로 자리에 앉았다!", "options": [
        ("제가 단톡방 파고 초대할게요. 다들 언제 시간 되시나요?", "A"),
        ("안녕하세요~ 잘 부탁드립니다! ㅎㅎ", "B"),
        ("(초대 수락만 하고 누군가 말할 때까지 가만히 있음)", "C"),
        ("톡방은 누가 팔까요? (휴대폰을 꺼낼 생각은 없음)" , "D")]},
    
    {"q": "2. [주제 선정] 첫 회의 시간, 어떤 주제로 할지 적막이 흐른다.", "options": [
        ("제가 생각해 온 주제 3가지 있는데, 한번 보실래요?", "A"),
        ("오, 그거 진짜 좋은 것 같아요! 그걸로 하시죠!", "B"),
        ("(투표 올라오면 제일 사람 많은 곳에 눈치껏 눌러야겠다!)", "C"),
        ("교수님이 어떤 주제로 하라고 하셨죠?", "D")]},
    
    {"q": "3. [역할 분담] 역할 눈치게임, 당신의 첫 마디는?", "options": [
        ("제가 기획이랑 PPT 할 테니, 자료조사 파트 나눠주세요.", "A"),
        ("저는 남는 거 아무거나 다 괜찮습니다!", "B"),
        ("(카톡 확인 안 하다가 남은거 배정됨)", "C"),
        ("자료조사는 네이버에서 찾으면 되는거 맞죠?", "D")]},
    
    {"q": "4. [자료 조사] 조원이 나무위키를 그대로 긁어와서 보냈다.", "options": [
        ("나무위키는 안돼서요. 논문이나 기사로 다시 찾아주실 수 있나요?", "A"),
        ("자료 찾으시느라 너무 고생 많으셨어요 ㅠㅠ!", "B"),
        ("(내 파트 아니니까 그냥 읽고 넘김)", "C"),
        ("이거 출처 표기는 어떻게 적나요?", "D")]},
    
    {"q": "5. [회의록] 교수님이 매주 회의록을 제출하라고 하셨다.", "options": [
        ("노션(Notion)에 완벽한 회의록 템플릿을 만들어 공유한다.", "A"),
        ("회의록 정리 너무 깔끔해요! 감사합니다!", "B"),
        ("(회의 때 한마디도 안 해서 회의록에 내 이름이 없음)", "C"),
        ("회의록 양식은 어디서 다운받나요?", "D")]},
    
    {"q": "6. [자료 취합] 각자 조사한 자료를 보내는 날, 당신의 파일은?", "options": [
        ("(조이름)_(수업)_(역할)_(이름)_최종.docx", "A"),
        ("제목없음.txt (텍스트만 대충 긁어서 보냄)", "B"),
        ("제출 시간 1시간 지나서 '앗 죄송해요 지금 보냅니다!'", "C"),
        ("파일 카톡으로 보내면 되나요, 메일로 보내나요? 제목은 어떤 식으로 보내요?", "D")]},
    
    {"q": "7. [PPT 제작] 취합된 자료로 PPT를 만들어야 한다.", "options": [
        ("폰트, 애니메이션, 색 조합까지 내가 직접 다 뜯어고친다.", "A"),
        ("와 PPT 진짜 예뻐요! 금손이시네요!", "B"),
        ("(PPT 완성본이 올라올 때까지 카톡방에 나타나지 않음)", "C"),
        ("그냥 PPT 다 다 이어붙이면 되나요?", "D")]},
    
    {"q": "8. [돌발 상황] 발표 전날 밤, 조원이 아프다며 잠수탔다!", "options": [
        ("심한말을 참으며 내가 그 파트 대본까지 밤새서 다 쓴다.", "A"),
        ("헐 어떡해요 ㅠㅠ 많이 아프신가요?", "B"),
        ("다른 사람이 해주겠지, 나도 알림 끄고 그냥 잔다.", "C"),
        ("그럼 내일 발표는 못 하겠네요?", "D")]},
    
    {"q": "9. [리허설] 내일이 발표인데 대본 리딩을 안 해봤다.", "options": [
        ("초시계 켜놓고 조원들 억양, 제스처까지 피드백한다.", "A"),
        ("다들 너무 잘하세요! 내일 무조건 A+ 각입니다!", "B"),
        ("대본 제대로 안 읽어보고 당일치기 함", "C"),
        ("이거 그냥 대본만 읽으면 되는거에요?", "D")]},
    
    {"q": "10. [발표 당일] 교수님의 날카로운 기습 질문! 분위기가 싸해졌다.", "options": [
        ("마이크 넘겨받아서 근거 자료 대며 방어율 100%로 대답함", "A"),
        ("조장(발표자)과 눈 마주치며 어색하게 웃음", "B"),
        ("내 발표 순서 끝나서 이미 딴생각 중", "C"),
        ("옆 사람한테 귓속말로 '방금 교수님이 뭐라고 하신 거예요?'", "D")]},
    
    {"q": "11. [상호 평가] 무임승차를 솎아낼 시간이다. 당신의 점수는?", "options": [
        ("기여도에 따라 철저하고 냉정하게 차등 점수 부여", "A"),
        ("그래도 한 학기 동안 정들었으니 다 같이 만점!", "B"),
        ("제출 기한 까먹어서 미제출 됨", "C"),
        ("상호평가 링크가 어디에 있나요?", "D")]},
    
    {"q": "12. [최종 성적] 과제가 모두 끝나고 성적이 B+이 떴다.", "options": [
        ("교수님께 기여도 소명 및 이의신청 메일 작성 중", "A"),
        ("그래도 다들 너무 고생하셨어요! 방학 잘 보내세요~", "B"),
        ("(이미 2주 전에 단톡방 나가서 없음)", "C"),
        ("성적 벌써 떴어요? 어디서 봐요?", "D")]}
]

# ==========================================
# 5. UI 로직
# ==========================================

# [로그인 단계]
if st.session_state.step == "login":
    st.subheader("🔒 테스트 시작 전 로그인이 필요합니다")
    tab1, tab2 = st.tabs(["로그인", "회원가입"])
    with tab1:
        id_in = st.text_input("아이디", key="login_id")
        pw_in = st.text_input("비밀번호", type="password", key="login_pw")
        if st.button("로그인", use_container_width=True):
            if id_in in st.session_state.users and st.session_state.users[id_in] == pw_in:
                
                # ⭐ [서버 로그 1] 로그인 성공 시
                current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                print(f"\n✅ [EC2 서버 로그 | {current_time}] 사용자 '{id_in}' 로그인 성공!")
                
                st.session_state.logged_in = True
                st.session_state.step = "quiz"
                st.rerun()
            else: st.error("로그인 정보가 올바르지 않습니다.")
    with tab2:
        new_id = st.text_input("새 아이디")
        new_pw = st.text_input("새 비밀번호", type="password")
        if st.button("회원가입", use_container_width=True):
            if new_id and new_pw:
                st.session_state.users[new_id] = new_pw
                st.success("가입 완료! 로그인 탭에서 로그인해 주세요.")
            else: st.warning("정보를 모두 입력해 주세요.")

# [퀴즈 단계]
elif st.session_state.step == "quiz":
    q_idx = st.session_state.q_idx
    total_q = len(questions)
    
    st.progress((q_idx + 1) / total_q)
    st.write(f"⏳ **프로젝트 진행도: {q_idx + 1} / {total_q}**")
    
    q_data = questions[q_idx]
    st.markdown(f"### {q_data['q']}")
    
    # 이전 선택값 기억 로직
    existing_ans = st.session_state.answers.get(q_idx, None)
    idx_to_select = None
    if existing_ans:
        for i, opt in enumerate(q_data["options"]):
            if opt[1] == existing_ans:
                idx_to_select = i
                break
    
    ans = st.radio("가장 가까운 본인의 행동을 골라주세요:", 
                   q_data["options"], 
                   format_func=lambda x: x[0], 
                   key=f"ans_{q_idx}", 
                   index=idx_to_select)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        if q_idx > 0:
            if st.button("👈 이전 단계", use_container_width=True):
                st.session_state.q_idx -= 1
                st.rerun()
                
    with col3:
        btn_label = "결과 확인하기 🚀" if q_idx == total_q - 1 else "다음 단계 👉"
        if st.button(btn_label, use_container_width=True):
            if ans:
                st.session_state.answers[q_idx] = ans[1] # A, B, C, D 만 저장
                
                # ⭐ [서버 로그 2] 답변 제출 및 다음/결과로 넘어갈 때
                current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                print(f"📝 [EC2 서버 로그 | {current_time}] {q_idx + 1}번 문항 답변 수신 완료: Type {ans[1]}")

                if q_idx + 1 < total_q:
                    st.session_state.q_idx += 1
                else:
                    st.session_state.step = "result"
                st.rerun()
            else:
                st.warning("답변을 선택하셔야 다음으로 넘어갈 수 있습니다!")

# [결과 단계]
elif st.session_state.step == "result":
    
    # ⭐ [서버 로그 3] 최종 결과 화면이 로드될 때 (가장 중요!)
    current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"🎯 [EC2 서버 로그 | {current_time}] 데이터 연산 완료. 최종 결과 페이지를 렌더링합니다.")
    
    st.balloons()
    st.header("🎯 당신의 조별과제 포지션 결과")
    
    # 저장된 A, B, C, D 개수 계산
    scores = {"A": 0, "B": 0, "C": 0, "D": 0}
    for q_num, type_char in st.session_state.answers.items():
        scores[type_char] += 1
    
    top_type = max(scores, key=scores.get)
    result = result_data[top_type]
    
    st.success(f"결과: {result['name']}")
    st.markdown(f"**🧐 팩트 폭행:** \n\n{result['desc']}")
    st.info(f"💡 **솔루션:** \n\n{result['solution']}")
    st.warning(f"🚀 **추천 도구:** \n\n{result['recommend']}")
    
    st.markdown("---")
    if st.button("🔄 처음부터 다시 테스트하기", use_container_width=True):
        
        # ⭐ [서버 로그 4] 테스트 초기화 시
        current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"🔄 [EC2 서버 로그 | {current_time}] 사용자가 세션을 초기화했습니다.")
        
        st.session_state.step = "login"
        st.session_state.q_idx = 0
        st.session_state.answers = {}
        st.rerun()