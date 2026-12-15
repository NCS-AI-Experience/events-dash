const form = document.getElementById("eventForm");

form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const submitButton = form.querySelector('button[type="submit"]');

    const event = {
        title: form.title.value,
        organiser: form.organiser.value,
        start_date: form.startDate.value,
        end_date: form.endDate.value,
        start_time: form.startTime.value,
        end_time: form.endTime.value,
        venue: form.venue.value,
        format: form.format.value,
        topic: form.topic.value,
        fee: form.fee.value,
        description: form.description.value,
        badge: form.badge.value,
        registration_url: form.url.value,
        contact: form.contact.value
    };

    submitButton.disabled = true;
    submitButton.textContent = "Creating Event...";

    try {
        const response = await fetch("/api/events", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(event)
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Failed to create event");
        }

        alert("Event created successfully! ID: " + result.event_id);
        form.reset();

    } catch (error) {
        alert(error.message);
    } finally {
        submitButton.disabled = false;
        submitButton.textContent = "Create Event";
    }
});