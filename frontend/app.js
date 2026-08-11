const API_BASE = "http://127.0.0.1:8000";


const $ = (id) => {
    return document.getElementById(id);
};



/* RESULT MESSAGE */

function showResult(id, message, type = "") {

    const element = $(id);

    element.textContent = message;

    element.className = `result ${type}`;
}



/* HEALTH CHECK */

async function checkHealth() {

    try {

        const response =
            await fetch(`${API_BASE}/health`);


        if (!response.ok) {
            throw new Error();
        }


        const data =
            await response.json();


        $("healthBadge").className =
            "health-badge online";


        $("healthBadge").innerHTML =
            '<span class="health-dot"></span> Gateway online';


        $("healthText").textContent =
            data.status || "OK";


    } catch {

        $("healthBadge").className =
            "health-badge";


        $("healthBadge").innerHTML =
            '<span class="health-dot"></span> Gateway offline';


        $("healthText").textContent =
            "Unavailable";

    }
}



/* REGISTER */

$("registerForm").addEventListener(
    "submit",
    async (event) => {

        event.preventDefault();


        const email =
            $("registerEmail").value.trim();


        const password =
            $("registerPassword").value;


        showResult(
            "registerResult",
            "Creating account..."
        );


        try {

            const response =
                await fetch(
                    `${API_BASE}/api/v1/auth/register` +
                    `?email=${encodeURIComponent(email)}` +
                    `&password=${encodeURIComponent(password)}`,
                    {
                        method: "POST",

                        headers: {
                            "Accept":
                                "application/json"
                        }
                    }
                );


            const data =
                await response.json();


            if (!response.ok) {

                throw new Error(
                    data.error ||
                    data.detail?.[0]?.msg ||
                    "Registration failed"
                );

            }


            showResult(
                "registerResult",

                `Account created successfully. User ID: ${data.id}`,

                "success"
            );


            /*
             * Automatically place the
             * credentials into Login.
             */

            $("loginEmail").value =
                email;


            $("loginPassword").value =
                password;


        } catch (error) {

            showResult(
                "registerResult",
                error.message,
                "error"
            );

        }

    }
);



/* LOGIN */

$("loginForm").addEventListener(
    "submit",
    async (event) => {

        event.preventDefault();


        const email =
            $("loginEmail").value.trim();


        const password =
            $("loginPassword").value;


        showResult(
            "loginResult",
            "Authenticating..."
        );


        try {

            const response =
                await fetch(
                    `${API_BASE}/api/v1/auth/login` +
                    `?email=${encodeURIComponent(email)}` +
                    `&password=${encodeURIComponent(password)}`,
                    {
                        method: "POST",

                        headers: {
                            "Accept":
                                "application/json"
                        }
                    }
                );


            const data =
                await response.json();


            if (!response.ok) {

                throw new Error(
                    data.error ||
                    data.detail?.[0]?.msg ||
                    "Login failed"
                );

            }


            /*
             * Store JWT in browser.
             */

            localStorage.setItem(
                "access_token",
                data.access_token
            );


            showResult(
                "loginResult",

                "Login successful. JWT token stored locally.",

                "success"
            );


            $("profileEmpty").textContent =
                "Authenticated. Click Get Profile.";


        } catch (error) {

            showResult(
                "loginResult",
                error.message,
                "error"
            );

        }

    }
);



/* PROFILE */

$("profileBtn").addEventListener(
    "click",
    async () => {

        const token =
            localStorage.getItem(
                "access_token"
            );


        if (!token) {

            $("profileEmpty").textContent =
                "Please login first.";

            return;
        }


        $("profileEmpty").textContent =
            "Loading profile...";


        $("profileEmpty")
            .classList
            .remove("hidden");


        try {

            const response =
                await fetch(
                    `${API_BASE}/api/v1/user/profile`,
                    {
                        headers: {
                            "Accept":
                                "application/json",

                            "Authorization":
                                `Bearer ${token}`
                        }
                    }
                );


            const data =
                await response.json();


            if (!response.ok) {

                throw new Error(
                    data.detail ||
                    data.error ||
                    "Profile request failed"
                );

            }


            $("profileEmpty")
                .classList
                .add("hidden");


            $("profileData")
                .classList
                .remove("hidden");


            $("profileData").innerHTML = `

                <div class="profile-item">

                    <small>
                        User ID
                    </small>

                    <strong>
                        ${escapeHtml(data.user_id)}
                    </strong>

                </div>


                <div class="profile-item">

                    <small>
                        Email
                    </small>

                    <strong>
                        ${escapeHtml(data.email)}
                    </strong>

                </div>


                <div class="profile-item">

                    <small>
                        Message
                    </small>

                    <strong>
                        ${escapeHtml(data.message)}
                    </strong>

                </div>

            `;


        } catch (error) {

            $("profileEmpty").textContent =
                error.message;

            $("profileData")
                .classList
                .add("hidden");

        }

    }
);



/* LOGOUT */

$("logoutBtn").addEventListener(
    "click",
    () => {

        localStorage.removeItem(
            "access_token"
        );


        $("profileData")
            .classList
            .add("hidden");


        $("profileEmpty")
            .classList
            .remove("hidden");


        $("profileEmpty").textContent =
            "Logged out. Login again to access your profile.";


        showResult(
            "loginResult",
            "Logged out."
        );

    }
);



/* REFRESH HEALTH */

$("refreshHealth").addEventListener(
    "click",
    checkHealth
);



/* HTML ESCAPING */

function escapeHtml(value) {

    return String(value ?? "")
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#039;");
}



/* INITIAL HEALTH CHECK */

checkHealth();


/*
 * Automatically check every 15 seconds.
 */

setInterval(
    checkHealth,
    15000
);

/* ========================================
   NOTIFICATION SERVICE STATUS
   ======================================== */

async function checkNotificationStatus() {

    try {

        const response = await fetch(
            `${API_BASE}/api/v1/notification/status`
        );

        if (!response.ok) {
            throw new Error();
        }

        const data = await response.json();


        /* Service status */

        $("notificationDot").className =
            "status-dot online";

        $("notificationStatus").textContent =
            "Connected";


        /* Last event */

        $("lastNotificationEvent").textContent =
            data.last_event || "No events yet";


        /* Last email */

        $("lastNotificationEmail").textContent =
            data.last_email || "No notification yet";


        /* Processing status */

        $("lastNotificationStatus").textContent =
            data.status || "Waiting for events";


    } catch (error) {

        $("notificationDot").className =
            "status-dot offline";

        $("notificationStatus").textContent =
            "Offline";


        $("lastNotificationEvent").textContent =
            "Unavailable";


        $("lastNotificationEmail").textContent =
            "Unavailable";


        $("lastNotificationStatus").textContent =
            "Notification Service unavailable";

    }
}


/* REFRESH BUTTON */

$("refreshNotification").addEventListener(
    "click",
    checkNotificationStatus
);


/* INITIAL CHECK */

checkNotificationStatus();


/* Refresh every 5 seconds */

setInterval(
    checkNotificationStatus,
    5000
);