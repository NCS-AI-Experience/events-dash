let allEvents = [];

async function loadAnalytics() {
    try {
        const [ncsResponse, externalResponse] = await Promise.all([
            fetch('/api/events'),
            fetch('/api/external-events')
        ]);

        if (!ncsResponse.ok || !externalResponse.ok) {
            throw new Error('Failed to retrieve events');
        }

        const ncsEvents = await ncsResponse.json();
        const externalEvents = await externalResponse.json();

        allEvents = [...ncsEvents, ...externalEvents];

        renderTable();

    } catch (error) {
        console.error(error);
        document.getElementById('analyticsTableBody').innerHTML =
            '<tr><td colspan="3">Failed to load events.</td></tr>';
    }
}

function renderTable() {
    const search = document.getElementById('searchEvent')
        .value.toLowerCase();

    const category = document.getElementById('categoryFilter').value;

    const filtered = allEvents.filter(event =>
        event.title.toLowerCase().includes(search) &&
        (category === 'all' || event.category === category)
    );

    filtered.sort((a, b) => b.visit_count - a.visit_count);

    const tbody = document.getElementById('analyticsTableBody');
    tbody.replaceChildren();

    if (!filtered.length) {
        tbody.innerHTML =
            '<tr><td colspan="3">No events found.</td></tr>';
        return;
    }

    filtered.forEach(event => {
        const row = tbody.insertRow();

        const categoryCell = row.insertCell();
        categoryCell.textContent = event.category.toUpperCase();
        categoryCell.className = `category-${event.category}`;

        row.insertCell().textContent = event.title;
        row.insertCell().textContent = event.visit_count;
    });
}

document.getElementById('searchEvent')
    .addEventListener('input', renderTable);

document.getElementById('categoryFilter')
    .addEventListener('change', renderTable);

loadAnalytics();