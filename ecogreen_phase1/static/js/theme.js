(() => {
    let appearance = "light";

    try {
        const storedAppearance = localStorage.getItem("ecogreenAppearance");
        if (storedAppearance === "light" || storedAppearance === "dark") {
            appearance = storedAppearance;
        }
    } catch (error) {
        appearance = "light";
    }

    document.documentElement.dataset.ecogreenAppearance = appearance;
    const themeColor = document.querySelector('meta[name="theme-color"]');
    if (themeColor) {
        themeColor.content = appearance === "light" ? "#FAF9F6" : "#090d0b";
    }
})();
