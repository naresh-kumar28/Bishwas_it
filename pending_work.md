# 📋 Bishwas IT Solution — Pending Work List

## 🔴 High Priority (Core Functionality)

### 1. Profile Page — Static Hai, Dynamic Nahi
- **File:** `apps/accounts/templates/profile.html`
- **Problem:** Profile form submit hone ke baad koi backend update nahi hoti. Hardcoded "NK" initials hain, user ka naam/phone/email save nahi hota.
- **Kya karna hai:**
  - `profile` view me `POST` handle karo
  - User ka `first_name`, `last_name`, `email`, `phone_number` save karo
  - Avatar/initials dynamic banao (user ke naam se)

---

### 2. Change Password — Static Hai, Backend Nahi
- **File:** `apps/accounts/templates/change_password.html`
- **Problem:** Form sirf Alpine.js se `successMsg = true` karta hai, koi actual password change nahi hoti.
- **Kya karna hai:**
  - `change_password` view me `POST` handle karo
  - `user.check_password(current)` verify karo, fir `user.set_password(new)` karo

---

### 3. Forgot Password — Koi Logic Nahi
- **File:** `apps/accounts/templates/forgot_password.html`
- **View:** `accounts/views.py` L298 — sirf `render` karta hai, koi email nahi bhejta
- **Kya karna hai:**
  - Email input se user dhundho
  - Password reset link send karo (Django built-in `PasswordResetView` ya custom OTP)

---

### 4. Addresses Page — Static Dummy Data
- **File:** `apps/accounts/templates/addresses.html`
- **Problem:** Hardcoded `addr1`, `addr2` Alpine variables hain, real database se addresses nahi aate
- **Kya karna hai:**
  - `addresses` view se `UserAddress.objects.filter(user=request.user)` pass karo
  - Add, Edit, Delete address forms database se connect karo

---



## 🟡 Medium Priority (Account Features)



### 7. Order Return Request
- **File:** `apps/accounts/templates/orders.html`
- **Problem:** `can_return: True` set hai delivered orders ke liye, but koi `Return` button/view nahi hai
- **Kya karna hai:** Return request submit karne ka form/view banana hai

---

### 8. Email Confirmation on Registration
- **Problem:** Registration ke baad koi welcome email nahi jaata
- **Kya karna hai:** `send_mail()` se welcome email bhejo registration ke baad

---


## 🟢 Low Priority (Nice to Have)

### 12. Admin Panel — Order Status Update from Admin
- Admin panel se order status change karna ka UI already hai — verify karo ki database me save hota hai

### 13. Cart Page — Save for Later / Move to Wishlist
- Cart item ko wishlist me move karne ka option nahi hai

### 14. Product Reviews System
- Products pe review/rating submit karne ka koi form nahi hai — rating sirf display hoti hai

### 15. SEO — Meta Tags
- Product detail pages pe dynamic OG tags (og:title, og:image) nahi hain

### 16. Mobile Responsiveness Check
- Checkout page mobile pe properly test karo (address form, payment buttons)

---

## ✅ Already Done (Reference)
- ✅ Orders page dynamic
- ✅ Order cancel working
- ✅ Wishlist model + guest wishlist
- ✅ Wishlist toggle AJAX (homepage, shop, product detail)
- ✅ Guest cart + wishlist merge on login/register
- ✅ Logout route working
- ✅ Horizontal scroll fix
- ✅ Wishlist remove without page reload
