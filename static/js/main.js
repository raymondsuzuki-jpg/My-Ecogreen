// EcoGreen shared frontend JavaScript.
// Page-specific interactions will be added as each screen is built.

const themeToggle = document.getElementById("theme-toggle");


themeToggle.addEventListener("click", function(){

    console.log("theme toggle clicked")
    document.body.classList.toggle("dark-theme")
    

})
;
