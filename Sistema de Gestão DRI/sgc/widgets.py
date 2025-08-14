import json
from django import forms
from django.utils.safestring import mark_safe

class ListaDinamicaWidget(forms.Widget):
    def format_value(self, value):
        if not value:
            return []
        if isinstance(value, str):
            try:
                return json.loads(value)
            except Exception:
                return []
        return value

    def render(self, name, value, attrs=None, renderer=None):
        values = self.format_value(value)

        # garantir que values seja lista
        if not isinstance(values, list):
            values = [str(values)] if values is not None else []

        html = f'<div id="container-{name}">'
        for val in values:
            val_escaped = forms.utils.escape(val)
            html += f'<input type="text" class="item-input" value="{val_escaped}" />'

        # input para adicionar novo
        html += f'<input type="text" class="item-input add-item" placeholder="Adicionar novo" />'

        # campo hidden que vai enviar o JSON da lista
        json_value = json.dumps(values)
        html += f'<input type="hidden" name="{name}" id="id_{name}" value=\'{json_value}\' />'

        html += '''
        <script>
        (function(){
            const container = document.getElementById("container-''' + name + '''");
            const hiddenInput = container.querySelector('input[type="hidden"]');

            function updateHidden() {
                const inputs = container.querySelectorAll('input.item-input');
                const items = [];
                inputs.forEach(function(input){
                    const val = input.value.trim();
                    if(val !== ''){
                        items.push(val);
                    }
                });
                hiddenInput.value = JSON.stringify(items);
            }

            container.addEventListener('input', function(e){
                if(e.target.classList.contains('add-item') && e.target.value.trim() !== ''){
                    e.target.classList.remove('add-item');
                    const newInput = e.target.cloneNode();
                    newInput.value = '';
                    newInput.classList.add('add-item');
                    container.insertBefore(newInput, hiddenInput);
                }
                updateHidden();
            });

            updateHidden();
        })();
        </script>
        '''
        html += '</div>'
        return mark_safe(html)

