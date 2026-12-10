const form = document.getElementById('form');
const firstnameInput = document.getElementById('firstname-input');
const lastnameInput = document.getElementById('lastname-input');
const emailInput = document.getElementById('email-input');
const passwordInput = document.getElementById('password-input');
const confirmPasswordInput = document.getElementById('confirm-password-input');


console.log ("yooo")
form.addEventListener('submit', (e)=> {
    //
    let errors = []

    if (firstnameInput){
        errors = getSignupFormErrors(firstnameInput.value, lastnameInput.value, emailInput.value, passwordInput.value, confirmPasswordInput.value)
    }
    else {
        errors = getLoginFormErrors(emailInput.value, passwordInput.value)
    }

    if (errors.length > 0){
        e.preventDefault()
    }
})


function getSignupFormErrors (firstname, email, password, repeatPassword){
    let errors= []
    if (firstname === '' || firstname == null){
        errors.push ('Full Name is required')
        firstnameInput.parentElement.classList.add('incorrect')
    }

     if (email === '' || email == null){
     errors.push ('Email is required')
     firstnameInput.parentElement.classList.add('incorrect')
    }

    if (password === '' || password == null){
        errors.push ('Password is required')
        firstnameInput.parentElement.classList.add('incorrect')
    }

    return errors;
}

