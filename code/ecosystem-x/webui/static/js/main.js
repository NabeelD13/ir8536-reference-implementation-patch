async function loadScripts() {
    const res = await fetch('/scripts');
    const scripts = await res.json();
    const list = document.getElementById('script-list');
    list.innerHTML = '';
    scripts.forEach(script => {
        const li = document.createElement('li');
        li.innerText = script.name;
        li.onclick = () => loadScript(script);
        list.appendChild(li);
    });
}

function loadScript(script) {
    document.getElementById('script-name').value = script.name;
    document.getElementById('script-body').value = script.script_body;
    document.getElementById('script-id').value = script.id;
}

async function saveScript() {
    const name = document.getElementById('script-name').value;
    const body = document.getElementById('script-body').value;
    await fetch('/scripts', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({name, script_body: body})
    });
    loadScripts();
}