# auth_extended.py
# Extended authentication features for Smart Expense Analyzer
# Includes mobile verification and password reset functionality

import streamlit as st
import pandas as pd
import hashlib
import random
import time
from datetime import datetime, timedelta
import os

# ==================== MOBILE VERIFICATION SETUP ====================

# File to store mobile numbers
MOBILE_FILE = "user_mobiles.csv"

def init_mobile_db():
    """Initialize mobile numbers database"""
    if not os.path.exists(MOBILE_FILE):
        df = pd.DataFrame(columns=['username', 'mobile', 'verified'])
        df.to_csv(MOBILE_FILE, index=False)

def load_mobile_data():
    """Load mobile data from file"""
    if os.path.exists(MOBILE_FILE):
        return pd.read_csv(MOBILE_FILE)
    return pd.DataFrame(columns=['username', 'mobile', 'verified'])

def save_mobile_data(df):
    """Save mobile data to file"""
    df.to_csv(MOBILE_FILE, index=False)

def get_user_mobile(username):
    """Get mobile number for a user"""
    try:
        df = load_mobile_data()
        if df.empty:
            return None, False
        
        user_data = df[df['username'] == username]
        if not user_data.empty:
            mobile = user_data.iloc[0]['mobile']
            verified = user_data.iloc[0]['verified']
            # Check if mobile is valid (not NaN, not empty)
            if pd.isna(mobile) or mobile == "" or mobile is None:
                return None, False
            return str(mobile), bool(verified)
        return None, False
    except Exception as e:
        print(f"Error in get_user_mobile: {e}")
        return None, False

def save_user_mobile(username, mobile):
    """Save or update user's mobile number"""
    try:
        df = load_mobile_data()
        
        # Remove existing entry for this user if exists
        df = df[df['username'] != username]
        
        # Add new entry
        new_row = pd.DataFrame([[username, str(mobile), False]], columns=['username', 'mobile', 'verified'])
        df = pd.concat([df, new_row], ignore_index=True)
        save_mobile_data(df)
        return True
    except Exception as e:
        print(f"Error in save_user_mobile: {e}")
        return False

def verify_user_mobile(username):
    """Mark user's mobile as verified"""
    try:
        df = load_mobile_data()
        df.loc[df['username'] == username, 'verified'] = True
        save_mobile_data(df)
        return True
    except Exception as e:
        print(f"Error in verify_user_mobile: {e}")
        return False

# ==================== OTP GENERATION ====================

def generate_otp():
    """Generate a 6-digit OTP"""
    return str(random.randint(100000, 999999))

# ==================== MODIFIED FUNCTION - ENHANCED OTP DISPLAY ====================
def send_otp_via_sms(mobile, otp):
    """
    Send OTP - Enhanced version with prominent visual display for testing
    """
    try:
        # Mask mobile number for display
        if mobile and len(mobile) >= 10:
            masked_mobile = mobile[:4] + "****" + mobile[-4:]
        else:
            masked_mobile = "********"
        
        # Store OTP in session state for reference
        st.session_state['last_generated_otp'] = otp
        st.session_state['last_otp_mobile'] = masked_mobile
        st.session_state['otp_display_time'] = datetime.now()
        
        # Create a beautiful, prominent OTP display
        st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            border: none;
            border-radius: 20px;
            padding: 30px;
            margin: 25px 0;
            text-align: center;
            box-shadow: 0 20px 40px rgba(0,0,0,0.3);
            animation: slideIn 0.5s ease-out;
            border: 2px solid rgba(255,255,255,0.2);
        ">
            <style>
            @keyframes slideIn {{
                from {{
                    transform: translateY(-20px);
                    opacity: 0;
                }}
                to {{
                    transform: translateY(0);
                    opacity: 1;
                }}
            }}
            @keyframes pulse {{
                0% {{ transform: scale(1); }}
                50% {{ transform: scale(1.02); }}
                100% {{ transform: scale(1); }}
            }}
            .otp-number {{
                animation: pulse 2s infinite;
                font-family: 'Courier New', monospace;
                background: rgba(255,255,255,0.15);
                border-radius: 15px;
                padding: 20px;
                margin: 15px 0;
                border: 2px dashed rgba(255,255,255,0.5);
                letter-spacing: 12px;
            }}
            </style>
            
            <div style="
                background: rgba(255,255,255,0.1);
                border-radius: 50%;
                width: 100px;
                height: 100px;
                margin: 0 auto 20px;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 50px;
                box-shadow: 0 10px 20px rgba(0,0,0,0.2);
                border: 3px solid rgba(255,255,255,0.3);
            ">
                📱
            </div>
            
            <h2 style="
                color: white; 
                margin: 0; 
                font-size: 24px; 
                font-weight: 600;
                text-transform: uppercase;
                letter-spacing: 2px;
                text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
            ">
                🔐 One-Time Password
            </h2>
            
            <p style="
                color: rgba(255,255,255,0.9); 
                margin: 10px 0 5px;
                font-size: 16px;
            ">
                Your verification code for
            </p>
            
            <p style="
                color: white; 
                margin: 0 0 15px;
                font-size: 20px;
                font-weight: bold;
                background: rgba(255,255,255,0.1);
                display: inline-block;
                padding: 8px 20px;
                border-radius: 50px;
            ">
                📞 {masked_mobile}
            </p>
            
            <div class="otp-number">
                <p style="
                    font-size: 56px; 
                    font-weight: 900; 
                    color: white; 
                    margin: 0;
                    text-shadow: 3px 3px 6px rgba(0,0,0,0.3);
                    font-family: 'Courier New', monospace;
                ">
                    {otp}
                </p>
            </div>
            
            <div style="
                display: flex;
                justify-content: center;
                gap: 30px;
                margin: 20px 0 0;
                color: rgba(255,255,255,0.8);
                font-size: 14px;
            ">
                <div style="text-align: center;">
                    <span style="font-size: 20px;">⏰</span><br>
                    {datetime.now().strftime('%H:%M:%S')}
                </div>
                <div style="text-align: center;">
                    <span style="font-size: 20px;">⏳</span><br>
                    5 min expiry
                </div>
            </div>
            
            <div style="
                margin-top: 25px;
                padding-top: 15px;
                border-top: 1px solid rgba(255,255,255,0.2);
            ">
                <p style="
                    color: #fbbf24; 
                    font-size: 14px; 
                    margin: 0;
                    font-weight: 500;
                ">
                    ⚠️ TEST MODE - In production, this would be sent via SMS
                </p>
            </div>
        </div>
        
        <div style="
            background: #1f2937;
            border-radius: 10px;
            padding: 15px;
            margin: 15px 0 25px;
            text-align: center;
            border-left: 5px solid #10b981;
        ">
            <p style="color: #10b981; margin: 0; font-size: 16px; font-weight: bold;">
                ✨ Copy this OTP: <span style="
                    background: #374151; 
                    padding: 8px 15px; 
                    border-radius: 8px; 
                    font-family: monospace;
                    font-size: 24px;
                    color: #fbbf24;
                    letter-spacing: 3px;
                ">{otp}</span>
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        # Also print to console with fancy formatting
        print("\n" + "="*60)
        print("🔐 OTP GENERATED".center(60))
        print("="*60)
        print(f"📱 Mobile: {mobile}")
        print(f"🔑 OTP Code: {otp}")
        print(f"⏰ Time: {datetime.now().strftime('%H:%M:%S')}")
        print(f"⏳ Expires in: 5 minutes")
        print("="*60 + "\n")
        
        return True
    except Exception as e:
        print(f"Error in send_otp_via_sms: {e}")
        st.error(f"❌ Failed to generate OTP: {str(e)}")
        return False

def store_otp(username, otp):
    """Store OTP with expiry (5 minutes) in session state (user-specific)"""
    # Store in session state with username to keep it user-specific
    if 'otp_storage' not in st.session_state:
        st.session_state.otp_storage = {}
    
    st.session_state.otp_storage[username] = {
        'otp': otp,
        'expiry': (datetime.now() + timedelta(minutes=5)).timestamp()
    }

def verify_otp(username, entered_otp):
    """Verify OTP for user"""
    try:
        if 'otp_storage' not in st.session_state:
            return False
        
        if username in st.session_state.otp_storage:
            stored = st.session_state.otp_storage[username]
            expiry_time = datetime.fromtimestamp(stored['expiry'])
            
            if datetime.now() < expiry_time and stored['otp'] == entered_otp:
                # Clear OTP after successful verification
                del st.session_state.otp_storage[username]
                return True
            elif datetime.now() >= expiry_time:
                # Clear expired OTP
                del st.session_state.otp_storage[username]
                return False
        return False
    except Exception as e:
        print(f"Error in verify_otp: {e}")
        return False

def clear_user_otp_session(username):
    """Clear OTP session data for a specific user"""
    if 'otp_storage' in st.session_state and username in st.session_state.otp_storage:
        del st.session_state.otp_storage[username]
    
    # Clear session state variables for this user
    if f'otp_sent_{username}' in st.session_state:
        del st.session_state[f'otp_sent_{username}']
    if f'otp_username_{username}' in st.session_state:
        del st.session_state[f'otp_username_{username}']

# ==================== PASSWORD RESET FUNCTIONS ====================

def hash_password(password):
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def reset_password(username, new_password):
    """Reset user password"""
    try:
        users_file = "users.csv"
        if os.path.exists(users_file):
            df_users = pd.read_csv(users_file)
            df_users.loc[df_users['username'] == username, 'password_hash'] = hash_password(new_password)
            df_users.to_csv(users_file, index=False)
            return True
        return False
    except Exception as e:
        print(f"Error in reset_password: {e}")
        return False

# ==================== MOBILE VERIFICATION UI ====================

def render_mobile_verification():
    """Render mobile number verification UI in settings"""
    st.markdown("### 📱 Mobile Number Verification")
    
    # Check if user is logged in
    if 'user' not in st.session_state:
        st.error("Please login first")
        return
    
    username = st.session_state.user
    mobile, verified = get_user_mobile(username)
    
    # Create user-specific session keys
    otp_sent_key = f'otp_sent_{username}'
    show_form_key = f'show_mobile_form_{username}'
    
    # Initialize user-specific session state
    if otp_sent_key not in st.session_state:
        st.session_state[otp_sent_key] = False
    if show_form_key not in st.session_state:
        st.session_state[show_form_key] = False
    
    # Show current verification status
    if verified and mobile:
        st.success("✅ **Your mobile number is verified**")
        if mobile and len(str(mobile)) >= 10:
            mobile_str = str(mobile)
            masked_mobile = mobile_str[:4] + "****" + mobile_str[-4:]
            st.info(f"📞 Registered: {masked_mobile}")
        else:
            st.info(f"📞 Registered: {mobile}")
        
        # Change mobile button
        if st.button("📱 Change Mobile Number", key=f"change_mobile_{username}", use_container_width=True):
            st.session_state[show_form_key] = True
            st.rerun()
    elif mobile and not verified:
        st.warning("⚠️ Mobile number pending verification")
        if len(str(mobile)) >= 10:
            mobile_str = str(mobile)
            masked_mobile = mobile_str[:4] + "****" + mobile_str[-4:]
            st.info(f"📞 Number: {masked_mobile}")
    
    # Show mobile form if not verified or user clicked change
    if not verified or st.session_state[show_form_key]:
        with st.form(f"mobile_verification_form_{username}"):
            st.markdown("#### Enter your mobile number")
            
            # Pre-fill with existing mobile if any
            default_mobile = mobile if mobile and not verified else ""
            
            mobile_input = st.text_input(
                "Mobile Number (10 digits)",
                max_chars=10,
                placeholder="Enter your 10-digit mobile number",
                value=default_mobile if default_mobile else "",
                help="Enter your 10-digit mobile number"
            )
            
            col1, col2 = st.columns(2)
            with col1:
                submit = st.form_submit_button("📲 Send OTP", use_container_width=True)
            with col2:
                if st.form_submit_button("❌ Cancel", use_container_width=True):
                    st.session_state[show_form_key] = False
                    st.rerun()
            
            if submit:
                if not mobile_input:
                    st.error("❌ Please enter mobile number")
                elif len(mobile_input) != 10:
                    st.error("❌ Mobile number must be 10 digits")
                elif not mobile_input.isdigit():
                    st.error("❌ Mobile number must contain only digits")
                else:
                    # Save mobile and send OTP
                    if save_user_mobile(username, mobile_input):
                        otp = generate_otp()
                        store_otp(username, otp)
                        
                        if send_otp_via_sms(mobile_input, otp):
                            st.session_state[otp_sent_key] = True
                            st.success(f"✅ OTP sent successfully!")
                            st.rerun()
                    else:
                        st.error("❌ Failed to save mobile number")
        
        # OTP Verification section
        if st.session_state[otp_sent_key]:
            st.markdown("---")
            st.markdown("#### 🔐 Enter OTP")
            st.markdown("*Enter the 6-digit OTP shown in the box above*")
            
            otp_input = st.text_input("Enter 6-digit OTP", max_chars=6, key=f"otp_input_{username}")
            
            col1, col2, col3 = st.columns([1, 1, 1])
            with col1:
                if st.button("✅ Verify OTP", key=f"verify_otp_btn_{username}", use_container_width=True):
                    if not otp_input:
                        st.error("❌ Please enter OTP")
                    elif len(otp_input) != 6:
                        st.error("❌ OTP must be 6 digits")
                    elif not otp_input.isdigit():
                        st.error("❌ OTP must contain only digits")
                    elif verify_otp(username, otp_input):
                        if verify_user_mobile(username):
                            st.session_state[otp_sent_key] = False
                            st.session_state[show_form_key] = False
                            st.success("✅ Mobile number verified successfully!")
                            st.balloons()
                            time.sleep(2)
                            st.rerun()
                        else:
                            st.error("❌ Failed to verify mobile")
                    else:
                        st.error("❌ Invalid or expired OTP")
            
            with col2:
                if st.button("🔄 Resend OTP", key=f"resend_otp_{username}", use_container_width=True):
                    mobile, _ = get_user_mobile(username)
                    if mobile:
                        otp = generate_otp()
                        store_otp(username, otp)
                        send_otp_via_sms(mobile, otp)
                        st.success("✅ New OTP sent!")
            
            with col3:
                if st.button("❌ Cancel", key=f"cancel_otp_{username}", use_container_width=True):
                    st.session_state[otp_sent_key] = False
                    st.session_state[show_form_key] = False
                    st.rerun()

# ==================== PASSWORD RESET UI ====================

def render_password_reset():
    """Render password reset UI"""
    st.markdown("### 🔐 Reset Password")
    
    username = st.session_state.user
    
    with st.form(f"password_reset_form_{username}"):
        current_password = st.text_input("Current Password", type="password", key=f"reset_current_{username}")
        new_password = st.text_input("New Password", type="password", key=f"reset_new_{username}", 
                                    help="Password must be at least 4 characters")
        confirm_password = st.text_input("Confirm New Password", type="password", key=f"reset_confirm_{username}")
        
        col1, col2 = st.columns(2)
        with col1:
            submit = st.form_submit_button("🔄 Update Password", use_container_width=True)
        with col2:
            cancel = st.form_submit_button("❌ Cancel", use_container_width=True)
        
        if submit:
            if not current_password or not new_password or not confirm_password:
                st.error("❌ All fields are required!")
            elif new_password != confirm_password:
                st.error("❌ New passwords do not match!")
            elif len(new_password) < 4:
                st.error("❌ Password must be at least 4 characters!")
            else:
                # Verify current password
                users_file = "users.csv"
                if os.path.exists(users_file):
                    try:
                        df_users = pd.read_csv(users_file)
                        user_data = df_users[df_users['username'] == username]
                        if not user_data.empty:
                            stored_hash = user_data.iloc[0]['password_hash']
                            if stored_hash == hash_password(current_password):
                                # Update password
                                if reset_password(username, new_password):
                                    st.success("✅ Password updated successfully!")
                                    st.balloons()
                                    time.sleep(2)
                                    st.rerun()
                                else:
                                    st.error("❌ Failed to update password")
                            else:
                                st.error("❌ Current password is incorrect")
                        else:
                            st.error("❌ User not found")
                    except Exception as e:
                        st.error(f"❌ Error: {e}")
                else:
                    st.error("❌ User database not found")
        
        if cancel:
            st.rerun()

# ==================== FORGOT PASSWORD UI (Login Page) ====================

def render_forgot_password():
    """Render forgot password UI on login page"""
    st.markdown("### 🔑 Forgot Password")
    st.markdown("Enter your username to reset password")
    
    username = st.text_input("Username", key="forgot_username")
    
    if st.button("📱 Send Reset OTP", use_container_width=True):
        if not username:
            st.error("❌ Please enter username")
        else:
            # Check if user exists
            users_file = "users.csv"
            if os.path.exists(users_file):
                try:
                    df_users = pd.read_csv(users_file)
                    if username in df_users['username'].values:
                        # Check if mobile exists
                        mobile, verified = get_user_mobile(username)
                        if mobile and verified:
                            # Send OTP
                            otp = generate_otp()
                            store_otp(f"reset_{username}", otp)
                            send_otp_via_sms(mobile, otp)
                            
                            st.session_state['reset_username'] = username
                            st.session_state['show_reset_otp'] = True
                            st.success(f"✅ OTP sent to registered mobile")
                            st.rerun()
                        else:
                            st.error("❌ No verified mobile number found for this user")
                            st.info("Please register and verify your mobile number first through Settings after login.")
                    else:
                        st.error("❌ Username not found")
                except Exception as e:
                    st.error(f"❌ Error: {e}")
            else:
                st.error("❌ User database not found")
    
    # OTP verification for password reset
    if st.session_state.get('show_reset_otp', False):
        st.markdown("---")
        st.markdown("#### Enter OTP to reset password")
        st.markdown("*Enter the 6-digit OTP shown in the box above*")
        
        otp = st.text_input("Enter 6-digit OTP", max_chars=6, key="reset_otp")
        new_password = st.text_input("New Password", type="password", key="reset_new_pass",
                                    help="Password must be at least 4 characters")
        confirm = st.text_input("Confirm Password", type="password", key="reset_confirm_pass")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✅ Verify & Reset", use_container_width=True):
                if not otp or not new_password or not confirm:
                    st.error("❌ All fields are required!")
                elif new_password != confirm:
                    st.error("❌ Passwords do not match!")
                elif len(new_password) < 4:
                    st.error("❌ Password must be at least 4 characters!")
                elif verify_otp(f"reset_{st.session_state['reset_username']}", otp):
                    if reset_password(st.session_state['reset_username'], new_password):
                        st.success("✅ Password reset successfully! Please login.")
                        st.session_state['show_reset_otp'] = False
                        st.session_state['show_forgot_password'] = False
                        time.sleep(2)
                        st.rerun()
                    else:
                        st.error("❌ Failed to reset password")
                else:
                    st.error("❌ Invalid or expired OTP")
        
        with col2:
            if st.button("❌ Cancel", use_container_width=True):
                st.session_state['show_reset_otp'] = False
                st.rerun()

# Initialize mobile database
init_mobile_db()