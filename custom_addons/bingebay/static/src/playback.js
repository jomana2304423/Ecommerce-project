// A media range request can mean preloading or seeking. Record actual playback instead.
document.addEventListener("playing", (event) => {
    const video = event.target;
    if (!(video instanceof HTMLVideoElement) || !video.closest(".bb") || video.dataset.reported) {
        return;
    }
    const path = video.getAttribute("src") || "";
    const token = document.querySelector('.bb form[action^="/BingeBay/save/"] input[name="csrf_token"]');
    if (!token || !/^\/BingeBay\/media\/\d+\/\d+$/.test(path)) {
        return;
    }
    video.dataset.reported = "1";
    fetch(path.replace("/media/", "/playing/"), {
        method: "POST",
        body: new URLSearchParams({ csrf_token: token.value }),
        credentials: "same-origin",
        redirect: "error",
    }).then((response) => {
        if (!response.ok) delete video.dataset.reported;
    }).catch(() => {
        delete video.dataset.reported;
    });
}, true);
