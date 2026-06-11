document.addEventListener("DOMContentLoaded", () => {
  const $navbarBurgers = Array.prototype.slice.call(
    document.querySelectorAll(".navbar-burger"),
    0
  );
  for (const el of $navbarBurgers) {
    el.addEventListener("click", () => {
      const target = el.dataset.target;
      const $target = document.getElementById(target);
      el.classList.toggle("is-active");
      $target.classList.toggle("is-active");
    });
  }
});

document.addEventListener("DOMContentLoaded", () => {
  const searchWrapper = document.getElementById("searchWrapper");
  const filterBox = document.getElementById("filterBox");
  const semiNavbar = document.querySelector(".semi-navbar");
  const filterButtons = document.querySelectorAll(".filter-button");

  searchWrapper.addEventListener("mouseenter", () => {
    filterBox.classList.add("visible");
    semiNavbar.classList.add("hidden");
  });

  searchWrapper.addEventListener("mouseleave", () => {
    filterBox.classList.remove("visible");
    semiNavbar.classList.remove("hidden");
  });

  for (const btn of filterButtons) {
    btn.addEventListener("click", () => {
      for (const b of filterButtons) {
        b.classList.remove("active");
      }
      btn.classList.add("active");
    });
  }
});

// function getCookie(name) {
//   let cookieValue = null;
//   if (document.cookie && document.cookie !== "") {
//     const cookies = document.cookie.split(";");
//     for (let i = 0; i < cookies.length; i++) {
//       const cookie = cookies[i].trim();
//       if (cookie.substring(0, name.length + 1) === name + "=") {
//         cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
//         break;
//       }
//     }
//   }
//   return cookieValue;
// }

// function atualizarContadorCarrinho() {
//   fetch("/total_itens_carrinho", {
//     method: "GET",
//     headers: {
//       "X-CSRFToken": getCookie("csrftoken"),
//     },
//     credentials: "same-origin",
//   })
//     .then((response) => response.json())
//     .then((data) => {
//       const badge = document.getElementById("cart-badge");
//       if (data.total > 0) {
//         badge.textContent = data.total;
//         badge.style.display = "inline-block";
//       } else {
//         badge.textContent = "0";
//         badge.style.display = "none";
//       }
//     })
//     .catch((error) => console.error("Erro ao atualizar carrinho:", error));
// }
