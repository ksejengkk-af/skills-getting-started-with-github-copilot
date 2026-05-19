document.addEventListener("DOMContentLoaded", () => {
  const activitiesList = document.getElementById("activities-list");
  const activitySelect = document.getElementById("activity");
  const signupForm = document.getElementById("signup-form");
  const messageDiv = document.getElementById("message");
  const todoForm = document.getElementById("todo-form");
  const todoInput = document.getElementById("todo-input");
  const todoList = document.getElementById("todo-list");
  const TODO_STORAGE_KEY = "student_todo_items";

  function loadTodos() {
    const rawTodos = localStorage.getItem(TODO_STORAGE_KEY);

    if (!rawTodos) {
      return [];
    }

    try {
      return JSON.parse(rawTodos);
    } catch (error) {
      console.error("Error loading todos:", error);
      return [];
    }
  }

  function saveTodos(todos) {
    localStorage.setItem(TODO_STORAGE_KEY, JSON.stringify(todos));
  }

  async function unregisterParticipant(activityName, participantEmail) {
    const response = await fetch(
      `/activities/${encodeURIComponent(activityName)}/participants?email=${encodeURIComponent(participantEmail)}`,
      {
        method: "DELETE",
      }
    );

    const result = await response.json();

    if (response.ok) {
      messageDiv.textContent = result.message;
      messageDiv.className = "success";
      messageDiv.classList.remove("hidden");
      setTimeout(() => {
        messageDiv.classList.add("hidden");
      }, 5000);
      await fetchActivities();
      return;
    }

    messageDiv.textContent = result.detail || "Unable to remove participant";
    messageDiv.className = "error";
    messageDiv.classList.remove("hidden");
  }

  function renderTodos() {
    const todos = loadTodos();
    todoList.innerHTML = "";

    if (todos.length === 0) {
      const emptyState = document.createElement("li");
      emptyState.className = "todo-empty";
      emptyState.textContent = "No tasks yet. Add one to get started.";
      todoList.appendChild(emptyState);
      return;
    }

    todos.forEach((todo) => {
      const todoItem = document.createElement("li");
      todoItem.className = `todo-item ${todo.completed ? "completed" : ""}`;

      const checkbox = document.createElement("input");
      checkbox.type = "checkbox";
      checkbox.checked = todo.completed;
      checkbox.setAttribute("aria-label", `Mark ${todo.text} as complete`);

      checkbox.addEventListener("change", () => {
        const updatedTodos = loadTodos().map((item) => {
          if (item.id === todo.id) {
            return { ...item, completed: checkbox.checked };
          }
          return item;
        });

        saveTodos(updatedTodos);
        renderTodos();
      });

      const textSpan = document.createElement("span");
      textSpan.className = "todo-text";
      textSpan.textContent = todo.text;

      const removeButton = document.createElement("button");
      removeButton.type = "button";
      removeButton.className = "todo-remove";
      removeButton.textContent = "Remove";
      removeButton.setAttribute("aria-label", `Remove task ${todo.text}`);

      removeButton.addEventListener("click", () => {
        const remainingTodos = loadTodos().filter((item) => item.id !== todo.id);
        saveTodos(remainingTodos);
        renderTodos();
      });

      todoItem.appendChild(checkbox);
      todoItem.appendChild(textSpan);
      todoItem.appendChild(removeButton);
      todoList.appendChild(todoItem);
    });
  }

  // Function to fetch activities from API
  async function fetchActivities() {
    try {
      const response = await fetch(`/activities?_=${Date.now()}`, { cache: "no-store" });
      const activities = await response.json();

      // Clear loading message
      activitiesList.innerHTML = "";
      activitySelect.innerHTML = '<option value="">-- Select an activity --</option>';

      // Populate activities list
      Object.entries(activities).forEach(([name, details]) => {
        const activityCard = document.createElement("div");
        activityCard.className = "activity-card";

        const spotsLeft = details.max_participants - details.participants.length;
        const participantsHtml =
          details.participants.length > 0
            ? `
              <ul class="participants-list">
                ${details.participants
                  .map(
                    (participant) => `
                  <li class="participant-item">
                    <span class="participant-email">${participant}</span>
                    <button
                      type="button"
                      class="participant-remove"
                      data-activity="${name}"
                      data-email="${participant}"
                      aria-label="Remove ${participant} from ${name}"
                      title="Unregister participant"
                    >&times;</button>
                  </li>
                `
                  )
                  .join("")}
              </ul>
            `
            : '<p class="participants-empty">No participants yet. Be the first to join!</p>';

        activityCard.innerHTML = `
          <h4>${name}</h4>
          <p>${details.description}</p>
          <p><strong>Schedule:</strong> ${details.schedule}</p>
          <p><strong>Availability:</strong> ${spotsLeft} spots left</p>
          <div class="participants-section">
            <p class="participants-title"><strong>Participants</strong></p>
            ${participantsHtml}
          </div>
        `;

        activitiesList.appendChild(activityCard);

        const removeButtons = activityCard.querySelectorAll(".participant-remove");
        removeButtons.forEach((button) => {
          button.addEventListener("click", () => {
            unregisterParticipant(button.dataset.activity, button.dataset.email);
          });
        });

        // Add option to select dropdown
        const option = document.createElement("option");
        option.value = name;
        option.textContent = name;
        activitySelect.appendChild(option);
      });
    } catch (error) {
      activitiesList.innerHTML = "<p>Failed to load activities. Please try again later.</p>";
      console.error("Error fetching activities:", error);
    }
  }

  // Handle form submission
  signupForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const email = document.getElementById("email").value;
    const activity = document.getElementById("activity").value;

    try {
      const response = await fetch(
        `/activities/${encodeURIComponent(activity)}/signup?email=${encodeURIComponent(email)}`,
        {
          method: "POST",
        }
      );

      const result = await response.json();

      if (response.ok) {
        messageDiv.textContent = result.message;
        messageDiv.className = "success";
        signupForm.reset();
        await fetchActivities();
      } else {
        messageDiv.textContent = result.detail || "An error occurred";
        messageDiv.className = "error";
      }

      messageDiv.classList.remove("hidden");

      // Hide message after 5 seconds
      setTimeout(() => {
        messageDiv.classList.add("hidden");
      }, 5000);
    } catch (error) {
      messageDiv.textContent = "Failed to sign up. Please try again.";
      messageDiv.className = "error";
      messageDiv.classList.remove("hidden");
      console.error("Error signing up:", error);
    }
  });

  todoForm.addEventListener("submit", (event) => {
    event.preventDefault();
    const taskText = todoInput.value.trim();

    if (!taskText) {
      return;
    }

    const todos = loadTodos();
    todos.push({ id: Date.now(), text: taskText, completed: false });

    saveTodos(todos);
    todoInput.value = "";
    renderTodos();
  });

  // Initialize app
  fetchActivities();
  renderTodos();
});
