// Firebase Authentication Handler
document.addEventListener('DOMContentLoaded', function() {
    const googleSignInBtn = document.getElementById('googleSignInBtn');
    const googleSignUpBtn = document.getElementById('googleSignUpBtn');
    let isAuthenticating = false; // Prevent multiple simultaneous requests
    
    async function handleGoogleAuth() {
        // Prevent multiple simultaneous popup requests
        if (isAuthenticating) {
            console.log('Authentication already in progress');
            return;
        }
        
        if (!window.firebaseAuth || !window.firebaseSignInWithPopup || !window.firebaseProvider) {
            alert('Firebase is not initialized. Please refresh the page.');
            return;
        }
        
        isAuthenticating = true;
        
        // Disable buttons during authentication
        if (googleSignInBtn) googleSignInBtn.disabled = true;
        if (googleSignUpBtn) googleSignUpBtn.disabled = true;
        
        try {
            console.log('Starting Google authentication...');
            const result = await window.firebaseSignInWithPopup(window.firebaseAuth, window.firebaseProvider);
            const user = result.user;
            console.log('Firebase authentication successful:', user.email);
            
            // Check email domain - only allow @karpagamtech.ac.in
            if (!user.email.endsWith('@karpagamtech.ac.in')) {
                alert('Only @karpagamtech.ac.in emails are allowed. Please use a college email address.');
                await window.firebaseAuth.signOut();
                return;
            }
            
            console.log('Email domain verified, sending to backend...');
            
            // Send to Django backend
            const csrfToken = getCookie('csrftoken');
            if (!csrfToken) {
                alert('CSRF token not found. Please refresh the page and try again.');
                return;
            }
            
            const response = await fetch('/auth/firebase/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrfToken
                },
                credentials: 'same-origin',
                body: JSON.stringify({
                    email: user.email,
                    displayName: user.displayName || '',
                    uid: user.uid
                })
            });
            
            console.log('Backend response status:', response.status);
            
            if (!response.ok) {
                const errorData = await response.json().catch(() => ({ error: 'Unknown error' }));
                alert('Authentication failed: ' + (errorData.error || 'Server error'));
                await window.firebaseAuth.signOut();
                return;
            }
            
            const data = await response.json();
            console.log('Backend response data:', data);
            
            if (data.success) {
                if (data.message) {
                    // Show message briefly before redirect
                    alert(data.message);
                }
                // Force redirect
                console.log('Redirecting to:', data.redirect || '/dashboard/');
                if (data.redirect) {
                    window.location.href = data.redirect;
                } else {
                    window.location.href = '/dashboard/';
                }
            } else {
                alert(data.error || 'Authentication failed');
                await window.firebaseAuth.signOut();
            }
        } catch (error) {
            console.error('Firebase auth error:', error);
            
            // Handle specific error codes
            if (error.code === 'auth/cancelled-popup-request') {
                // User cancelled or popup was blocked - don't show error
                console.log('Authentication popup was cancelled');
            } else if (error.code === 'auth/popup-closed-by-user') {
                // User closed the popup - don't show error
                console.log('Authentication popup was closed by user');
            } else if (error.code === 'auth/popup-blocked') {
                alert('Popup was blocked. Please allow popups for this site and try again.');
            } else if (error.code === 'auth/unauthorized-domain') {
                alert('Domain not authorized in Firebase.\n\nTo fix this:\n1. Go to Firebase Console (console.firebase.google.com)\n2. Select your project: campuscraft-131b6\n3. Go to Authentication > Settings > Authorized domains\n4. Add: localhost, 127.0.0.1, and your domain\n\nFor now, please use email/password signup instead.');
            } else {
                alert('Authentication failed: ' + (error.message || error.code || 'Unknown error'));
            }
        } finally {
            // Re-enable buttons
            isAuthenticating = false;
            if (googleSignInBtn) googleSignInBtn.disabled = false;
            if (googleSignUpBtn) googleSignUpBtn.disabled = false;
        }
    }
    
    if (googleSignInBtn) {
        googleSignInBtn.addEventListener('click', handleGoogleAuth);
    }
    
    if (googleSignUpBtn) {
        googleSignUpBtn.addEventListener('click', handleGoogleAuth);
    }
    
    // Helper function to get CSRF token
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }
});

