// Click-to-enlarge for images wrapped in a link with class "zoom":
//   [![Alt text](/assets/images/x.jpg){: .framed }](/assets/images/x.jpg "Caption"){: .zoom .float-right }
// Without JavaScript the link simply opens the full-size image.
(function () {
  'use strict';
  var dlg, big, cap;

  function build() {
    dlg = document.createElement('dialog');
    dlg.className = 'zoom-dialog';
    dlg.setAttribute('aria-label', 'Enlarged image');
    dlg.innerHTML = '<figure><img alt=""><figcaption></figcaption></figure>'
                  + '<button type="button" class="zoom-close" aria-label="Close">&times;</button>';
    big = dlg.querySelector('img');
    cap = dlg.querySelector('figcaption');
    // Any click (image, backdrop or the button) closes it; Esc is handled by <dialog>
    dlg.addEventListener('click', function () { dlg.close(); });
    document.body.appendChild(dlg);
  }

  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a.zoom');
    if (!a || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    if (typeof HTMLDialogElement !== 'function') return; // old browser: follow the link
    e.preventDefault();
    if (!dlg) build();
    var img = a.querySelector('img');
    big.src = a.href;
    big.alt = img ? img.alt : '';
    cap.textContent = a.title || (img ? img.alt : '');
    dlg.showModal();
    dlg.querySelector('.zoom-close').focus();
  });
})();
