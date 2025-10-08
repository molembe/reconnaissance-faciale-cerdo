# 🚀 Script de publication CERDO sur GitHub
# Exécutez ce script après avoir créé le dépôt sur GitHub

Write-Host "🎯 CERDO - Publication sur GitHub" -ForegroundColor Cyan
Write-Host "=================================" -ForegroundColor Cyan

# Demander le nom d'utilisateur GitHub
$username = Read-Host "📝 Entrez votre nom d'utilisateur GitHub"

if ([string]::IsNullOrWhiteSpace($username)) {
    Write-Host "❌ Nom d'utilisateur requis !" -ForegroundColor Red
    exit 1
}

Write-Host "🔗 Configuration du remote GitHub..." -ForegroundColor Yellow
$repoUrl = "https://github.com/$username/reconnaissance-faciale-cerdo.git"

try {
    # Ajouter le remote
    git remote add origin $repoUrl
    Write-Host "✅ Remote ajouté : $repoUrl" -ForegroundColor Green
    
    # Vérifier l'état du dépôt
    Write-Host "📊 Vérification de l'état..." -ForegroundColor Yellow
    git status --short
    
    # Push vers GitHub
    Write-Host "🚀 Publication vers GitHub..." -ForegroundColor Yellow
    git push -u origin main
    
    Write-Host "" 
    Write-Host "🎉 Succès ! Votre projet CERDO est maintenant sur GitHub !" -ForegroundColor Green
    Write-Host "🌐 URL : https://github.com/$username/reconnaissance-faciale-cerdo" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "📋 Prochaines étapes recommandées :" -ForegroundColor Yellow
    Write-Host "   1. Vérifiez que tous les fichiers sont visibles sur GitHub" -ForegroundColor White
    Write-Host "   2. Activez GitHub Pages pour la documentation (optionnel)" -ForegroundColor White  
    Write-Host "   3. Ajoutez des topics/tags à votre dépôt" -ForegroundColor White
    Write-Host "   4. Créez votre première release/tag" -ForegroundColor White
    
} catch {
    Write-Host "❌ Erreur lors de la publication :" -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
    Write-Host ""
    Write-Host "💡 Solutions possibles :" -ForegroundColor Yellow
    Write-Host "   1. Vérifiez que le dépôt existe sur GitHub" -ForegroundColor White
    Write-Host "   2. Vérifiez votre authentification Git" -ForegroundColor White
    Write-Host "   3. Utilisez 'git remote remove origin' si déjà configuré" -ForegroundColor White
}

Write-Host ""
Read-Host "Appuyez sur Entrée pour fermer"