import streamlit as st
import google.generativeai as genai
import stripe

# --- כאן אתה שם את הקודים האמיתיים שלך במקום הטקסט בעברית ---
GOOGLE_KEY = "הדבק_כאן_את_הקוד_הארוך_מגוגל"
PRICE_ID = "price_1TgjpZDzvlptRYG7S1prpJ1r"
STRIPE_KEY = "הדבק_כאן_את_הקוד_הארוך_מסטראייפ_שמתחיל_ב_sk_test"
# -------------------------------------------------------------

stripe.api_key = STRIPE_KEY
stripe_price_id = PRICE_ID
genai.configure(api_key=GOOGLE_KEY)

st.title("AI משפטי לעורכי דין ⚖️")

def create_checkout_session():
    session = stripe.checkout.Session.create(
        payment_method_types=['card'],
        line_items=[{'price': stripe_price_id, 'quantity': 1}],
        mode='subscription',
        success_url="https://streamlit.io",
        cancel_url="https://streamlit.io",
    )
    return session.url

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    st.subheader("כניסת מנויים מורשים")
    user_email = st.text_input("הכנס את כתובת האימייל שלך:")
    
    if st.button("התחבר ובדוק סטטוס מנוי"):
        if user_email:
            try:
                customers = stripe.Customer.list(email=user_email, limit=1)
                if customers.data:
                    customer_id = customers.data.id
                    subscriptions = stripe.Subscription.list(customer=customer_id, status='active')
                    if subscriptions.data:
                        st.session_state.authenticated = True
                        st.success("המנוי פעיל! ברוך הבא.")
                        st.rerun()
                    else:
                        st.error("נמצא חשבון, אך אין מנוי חודשי פעיל.")
                else:
                    st.error("כתובת האימייל לאמצאה במערכת המנויים.")
            except Exception as e:
                st.error("שגיאה בבדיקת המנוי. אנא נסה שנית.")
        else:
            st.warning("אנא הכנס אימייל.")
            
    st.write("---")
    st.subheader("אין לך מנוי עדיין? הצטרף עכשיו!")
    try:
        checkout_url = create_checkout_session()
        st.markdown(f'[**לחץ כאן כדי לרכוש מנוי חודשי מאובטח ב-Stripe**]({checkout_url})')
    except Exception as e:
        st.write("מערכת התשלומים בטעינה...")

else:
    st.sidebar.success("מנוי פעיל")
    if st.sidebar.button("התנתק"):
        st.session_state.authenticated = False
        st.rerun()

    system_instruction = (
        "אתה עוזר משפטי וירטואלי מתקדם עבור עורכי דין בישראל. "
        "תפקידך לסייע בניתוח מסמכים, ניסוח מכתבים משפטיים, ומציאת טיעונים. "
        "תענה תמיד בעברית רשמית, מקצועית ומשפטית. "
        "הערה חשובה: תמיד תזכיר בסוף דבריך שהמידע מהווה כלי עזר בלבד ואינו החלפה לייעוץ משפטי פורמלי."
    )

    model = genai.GenerativeModel(
        model_name="gemini-1.5-flash",
        system_instruction=system_instruction
    )

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    if prompt := st.chat_input("שאל שאלה משפטית, או בקש ניסוח של מכתב..."):
        with st.chat_message("user"):
            st.markdown(prompt)
        st.session_state.messages.append({"role": "user", "content": prompt})

        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            chat = model.start_chat(history=[])
            response = chat.send_message(prompt)
            full_response = response.text
            message_placeholder.markdown(full_response)
        
        st.session_state.messages.append({"role": "assistant", "content": full_response})
