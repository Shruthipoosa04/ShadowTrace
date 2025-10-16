const step1 = document.querySelector(".containers1"),
      step2 = document.querySelector(".containers2"),
      step3 = document.querySelector(".containers3"),
      emailAddress = document.getElementById("emailaddress"),
      verifyEmail = document.getElementById("verifyEmail"),
      inputs = document.querySelectorAll(".otp-group input"),
      nextButton = document.querySelector(".nextButton"),
      verifyButton = document.querySelector(".verifyButton");

let generatedOTP = ""; // Store OTP globally

window.addEventListener("load", () => {
    emailjs.init("wFPpY6pip7-NyWEZv");
    step2.style.display = "none";
    step3.style.display = "none";
    nextButton.classList.add("disable");
    verifyButton.classList.add("disable");
});

const validateEmail = (email) => {
    let re = /\S+@\S+\.\S+/;
    if (re.test(email)) {
        nextButton.classList.remove("disable");
    } else {
        nextButton.classList.add("disable");
    }
};

const serviceID = "service_rirkrm4";
const templateID = "template_efgi9oj";

nextButton.addEventListener("click", () => {
    const otp = Math.floor(100000 + Math.random() * 900000);
    generatedOTP = otp.toString(); // Store the OTP
    const now = new Date();
    const expiration = new Date(now.getTime() + 15 * 60000);
    const formattedTime = expiration.toLocaleTimeString();

    let templateParams = {
        email: emailAddress.value,
        passcode: otp,
        time: formattedTime,
    };

    console.log("Sending OTP to:", emailAddress.value);

    emailjs.send(serviceID, templateID, templateParams)
        .then((response) => {
            console.log("Email sent successfully", response);
            verifyEmail.innerText = emailAddress.value;
            step1.style.display = "none";
            step2.style.display = "block";
        })
        .catch((error) => {
            console.error("Email failed to send", error);
            alert("Failed to send email. Check console for details.");
        });

    // Input auto-move and backspace
    inputs.forEach((input, index) => {
        input.addEventListener("input", () => {
            if (input.value.length === 1 && index < inputs.length - 1) {
                inputs[index + 1].focus();
            }

            // Enable verify button only when all digits are entered
            let allFilled = [...inputs].every(inp => inp.value.length === 1);
            if (allFilled) {
                verifyButton.classList.remove("disable");
            } else {
                verifyButton.classList.add("disable");
            }
        });

        input.addEventListener("keydown", (e) => {
            if (e.key === "Backspace" && input.value === "" && index > 0) {
                inputs[index - 1].focus();
            }
        });
    });
});

verifyButton.addEventListener("click", () => {
    let enteredOTP = "";
    inputs.forEach(input => {
        enteredOTP += input.value;
    });

    if (enteredOTP === generatedOTP) {
    step2.style.display = "none";
    step3.style.display = "block";
    
    // Redirect after 3 seconds
    setTimeout(() => {
        window.location.href = "/results"; // adjust route accordingly
    }, 3000);
}
        
 else {
        alert("Incorrect OTP. Please try again.");
    }
});

window.validateEmail = validateEmail;
