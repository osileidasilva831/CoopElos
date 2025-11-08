(function(){
    // Initialize Inputmask on inputs that include a data-mask attribute
    function initInputMasks(root) {
        root = root || document;
        var masked = root.querySelectorAll('[data-mask]');
        masked.forEach(function (el) {
            var maskType = el.getAttribute('data-mask');
            try {
                if (maskType === 'phone-br') {
                    Inputmask({ mask: ['(99) 99999-9999', '(99) 9999-9999'], keepStatic: true }).mask(el);
                } else if (maskType === 'phone-br-landline') {
                    Inputmask({ mask: '(99) 9999-9999' }).mask(el);
                } else if (maskType === 'cpf') {
                    Inputmask({ mask: '999.999.999-99' }).mask(el);
                } else if (maskType === 'cep') {
                    Inputmask({ mask: '99999-999' }).mask(el);
                } else {
                    if (maskType && maskType.indexOf('mask:') === 0) {
                        var pattern = maskType.split(':')[1];
                        Inputmask({ mask: pattern }).mask(el);
                    }
                }
            } catch (err) {
                // Fail silently in admin to avoid breaking admin UI
                console.warn('Inputmask init failed for element', el, err);
            }
        });
    }

    // Bloqueia submit do formulário ao pressionar Enter em campos de input (exceto textarea e submit/button)
    function preventEnterSubmitOnForms(root) {
        root = root || document;
        var forms = root.querySelectorAll('form');
        forms.forEach(function(form) {
            form.addEventListener('keydown', function(e) {
                if (e.key === 'Enter') {
                    var tag = e.target.tagName.toLowerCase();
                    var type = e.target.type ? e.target.type.toLowerCase() : '';
                    if (tag === 'textarea') return; // permite Enter em textarea
                    if (type === 'submit' || type === 'button') return; // permite Enter em botões
                    if (tag === 'input' || tag === 'select') {
                        e.preventDefault();
                        // Move para o próximo campo visível
                        var inputs = Array.from(form.querySelectorAll('input, select, textarea')).filter(function(el) {
                            return !el.disabled && el.type !== 'hidden' && el.offsetParent !== null;
                        });
                        var idx = inputs.indexOf(e.target);
                        if (idx > -1 && idx < inputs.length - 1) {
                            inputs[idx + 1].focus();
                        }
                    }
                }
            });
        });
    }

    // Run on DOMContentLoaded
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', function () { initInputMasks(document); });
    } else {
        initInputMasks(document);
    }

    // Executa também para forms do admin
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', function () {
            preventEnterSubmitOnForms(document);
        });
    } else {
        preventEnterSubmitOnForms(document);
    }

    // Also initialize on Django's inlined formset add events (if used)
    // Django admin triggers an event 'formset:added' on document for new inlines
    document.addEventListener('formset:added', function (e) {
        initInputMasks(e.target);
    });
})();
