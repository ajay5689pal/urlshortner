async function shorten() {
    const url = document.getElementById("url").value;
    const custom = document.getElementById("custom").value;

    const res = await fetch('/shorten', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url, custom })
    });

    const data = await res.json();

    if (data.error) {
        document.getElementById("result").innerText = data.error;
    } else {
        document.getElementById("result").innerHTML =
            `<a href="${data.short_url}" target="_blank">${data.short_url}</a>`;
    }
}