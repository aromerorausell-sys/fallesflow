"""Arregla los nombres de calle con caracteres perdidos (Á/Í) en la exportación del Ajuntament."""
I={"AGUST","BLANQUER","GERMAN","JOAQU","MAT","PAV","P","SERRER","V","ZAID","GEN"}  # palabras con Í
def arreglar(n):
    import re
    def rep(m):
        pre=m.group(1); return pre+("Í" if pre.split(".")[-1] in I else "Á")+m.group(2)
    return re.sub(r"([A-ZÑÓÉÚÜ\.]*)�\?([A-ZÑÓÉÚÜ]*)",rep,n)
