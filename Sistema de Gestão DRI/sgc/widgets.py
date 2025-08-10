from django import forms
from django.utils.safestring import mark_safe

class ListaDinamicaWidget(forms.Widget):
    def format_value(self, value):
        if not value:
            return []
        if isinstance(value, str):
            try:
                return json.loads(value)
            except:
                return []
        return value

    def render(self, name, value, attrs=None, renderer=None):
        values = self.format_value(value)
        html = f'<div class="lista-dinamica" data-name="{name}">'
        for val in values:
            html += f'<input type="text" name="{name}" value="{val}" class="form-control" style="margin-bottom:4px;"/>'
        # Input vazio para adicionar novo item
        html += f'<input type="text" name="{name}" value="" class="form-control add-item" placeholder="Adicionar novo" />'
        html += '</div>'
        html += '''
        <script>
        (function(){
            var container = document.currentScript.previousElementSibling;
            container.addEventListener('input', function(e){
                if(e.target.classList.contains('add-item') && e.target.value.trim() !== ''){
                    e.target.classList.remove('add-item');
                    var novo = e.target.cloneNode();
                    novo.value = '';
                    novo.classList.add('add-item');
                    container.appendChild(novo);
                }
            });
        })();
        </script>
        '''
        return mark_safe(html)